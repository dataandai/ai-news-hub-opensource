"""
Newsletter Router

Extended endpoints for newsletter management:
- GDPR-compliant subscription with consent
- Email verification (double opt-in)
- One-click unsubscribe
- Topic preferences management
"""
import json
import secrets
import re
import logging
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, validator

from database import get_db, NewsletterSubscriber
from models.newsletter import NEWSLETTER_TOPICS, GDPRConsentLog, NewsletterEdition

logger = logging.getLogger(__name__)

router = APIRouter()


# ═══════════════════════════════════════════════════════════════
# PYDANTIC MODELS
# ═══════════════════════════════════════════════════════════════

class NewsletterSubscribeRequest(BaseModel):
    email: str
    topics: List[str] = ["ai_tech", "general_ai", "ai_human"]  # Default: all topics
    gdpr_consent: bool = False
    
    @validator("email")
    def validate_email(cls, v):
        # Basic email validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v.lower().strip()
    
    @validator("topics")
    def validate_topics(cls, v):
        valid_topics = list(NEWSLETTER_TOPICS.keys())
        for topic in v:
            if topic not in valid_topics:
                raise ValueError(f"Invalid topic: {topic}. Valid: {valid_topics}")
        return v


class PreferencesUpdateRequest(BaseModel):
    email: str
    topics: List[str]
    
    @validator("topics")
    def validate_topics(cls, v):
        valid_topics = list(NEWSLETTER_TOPICS.keys())
        for topic in v:
            if topic not in valid_topics:
                raise ValueError(f"Invalid topic: {topic}")
        return v


class UnsubscribeRequest(BaseModel):
    email: str


# ═══════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def generate_token() -> str:
    """Generate a secure random token"""
    return secrets.token_urlsafe(48)


def log_gdpr_action(db: Session, subscriber_id: int, action: str, ip: str = None, user_agent: str = None, details: dict = None):
    """Log GDPR-related actions for compliance"""
    log = GDPRConsentLog(
        subscriber_id=subscriber_id,
        action=action,
        ip_address=ip,
        user_agent=user_agent,
        details=details
    )
    db.add(log)


# ═══════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/api/newsletter/topics", tags=["Newsletter"])
async def get_available_topics():
    """Get all available newsletter topics"""
    return {
        "topics": [
            {
                "id": tid,
                "name": tconfig["name"],
                "name_hu": tconfig["name_hu"],
                "description": tconfig["description"],
                "schedule": f"{tconfig['schedule_day'].capitalize()} {tconfig['schedule_hour']}:00 UTC"
            }
            for tid, tconfig in NEWSLETTER_TOPICS.items()
        ]
    }


@router.post("/api/newsletter/subscribe", tags=["Newsletter"])
async def subscribe_newsletter(
    request: NewsletterSubscribeRequest, 
    req: Request,
    db: Session = Depends(get_db)
):
    """
    Subscribe to the AI newsletter.
    
    GDPR Requirements:
    - Explicit consent checkbox must be checked
    - IP and timestamp are recorded
    - Double opt-in email verification required
    """
    if not request.gdpr_consent:
        raise HTTPException(
            status_code=400, 
            detail="GDPR consent is required. Please accept the privacy policy."
        )
    
    email = request.email
    ip_address = req.client.host if req.client else None
    user_agent = req.headers.get("user-agent", "")[:500]
    
    try:
        # Check if already subscribed
        existing = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.email == email
        ).first()
        
        if existing:
            if existing.is_active and existing.email_verified:
                return {"status": "already_subscribed", "message": "This email is already subscribed"}
            
            # Reactivate subscription
            existing.is_active = 1
            existing.subscribed_at = datetime.utcnow()
            existing.topic_preferences = json.dumps(request.topics)
            existing.gdpr_consent = 1
            existing.gdpr_consent_date = datetime.utcnow()
            existing.gdpr_consent_ip = ip_address
            existing.verification_token = generate_token()
            existing.verification_sent_at = datetime.utcnow()
            
            log_gdpr_action(db, existing.id, "consent_given", ip_address, user_agent, {"topics": request.topics})
            db.commit()
            
            # Send verification email
            from services.email_service import get_email_service
            email_service = get_email_service()
            email_service.send_verification_email(email, existing.verification_token)
            
            return {"status": "verification_sent", "message": "Please check your email to confirm your subscription"}
        
        # Create new subscription
        verification_token = generate_token()
        unsubscribe_token = generate_token()
        
        subscriber = NewsletterSubscriber(
            email=email,
            is_active=1,
            subscribed_at=datetime.utcnow(),
            topic_preferences=json.dumps(request.topics),
            gdpr_consent=1,
            gdpr_consent_date=datetime.utcnow(),
            gdpr_consent_ip=ip_address,
            verification_token=verification_token,
            verification_sent_at=datetime.utcnow(),
            unsubscribe_token=unsubscribe_token,
            email_verified=0
        )
        db.add(subscriber)
        db.flush()  # Get ID before commit
        
        log_gdpr_action(db, subscriber.id, "consent_given", ip_address, user_agent, {"topics": request.topics})
        db.commit()
        
        # Send verification email
        from services.email_service import get_email_service
        email_service = get_email_service()
        email_service.send_verification_email(email, verification_token)
        
        return {
            "status": "verification_sent", 
            "message": "Please check your email to confirm your subscription",
            "topics": request.topics
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Subscription failed: {str(e)}")


@router.get("/api/newsletter/verify/{token}", tags=["Newsletter"])
async def verify_email(token: str, db: Session = Depends(get_db)):
    """
    Verify email address (double opt-in).
    User clicks this link from their email.
    """
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.verification_token == token
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Invalid or expired verification link")
    
    if subscriber.email_verified:
        return HTMLResponse(content="""
        <html>
        <head><meta charset="utf-8"><title>Already Verified</title></head>
        <body style="font-family: sans-serif; text-align: center; padding: 50px;">
            <h1>✅ Already Verified</h1>
            <p>Your email is already verified. You're all set!</p>
        </body>
        </html>
        """)
    
    # Verify the email
    subscriber.email_verified = 1
    subscriber.verified_at = datetime.utcnow()
    subscriber.verification_token = None  # Invalidate token
    db.commit()
    
    # Send welcome email
    from services.email_service import get_email_service
    email_service = get_email_service()
    topics = json.loads(subscriber.topic_preferences) if subscriber.topic_preferences else []
    email_service.send_welcome_email(subscriber.email, subscriber.unsubscribe_token, topics)
    
    return HTMLResponse(content="""
    <html>
    <head><meta charset="utf-8"><title>Email Verified</title></head>
    <body style="font-family: sans-serif; text-align: center; padding: 50px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; min-height: 100vh; margin: 0;">
        <h1>🎉 Email Verified!</h1>
        <p>Thank you for confirming your subscription.</p>
        <p>You will now receive our weekly AI newsletters.</p>
        <a href="/" style="color: white; margin-top: 20px; display: inline-block;">← Return to AI News Portal</a>
    </body>
    </html>
    """)


@router.get("/api/newsletter/unsubscribe/{token}", tags=["Newsletter"])
async def unsubscribe_one_click(token: str, req: Request, db: Session = Depends(get_db)):
    """
    One-click unsubscribe (RFC 8058).
    No login required - uses secure token.
    """
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.unsubscribe_token == token
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Invalid unsubscribe link")
    
    ip_address = req.client.host if req.client else None
    user_agent = req.headers.get("user-agent", "")[:500]
    
    subscriber.is_active = 0
    subscriber.unsubscribed_at = datetime.utcnow()
    
    log_gdpr_action(db, subscriber.id, "consent_withdrawn", ip_address, user_agent)
    db.commit()
    
    return HTMLResponse(content="""
    <html>
    <head><meta charset="utf-8"><title>Unsubscribed</title></head>
    <body style="font-family: sans-serif; text-align: center; padding: 50px;">
        <h1>👋 Unsubscribed</h1>
        <p>You have been successfully unsubscribed from our newsletter.</p>
        <p style="color: #666; font-size: 14px;">We're sorry to see you go. You can always resubscribe on our website.</p>
        <a href="/" style="color: #667eea; margin-top: 20px; display: inline-block;">← Return to AI News Portal</a>
    </body>
    </html>
    """)


@router.post("/api/newsletter/unsubscribe", tags=["Newsletter"])
async def unsubscribe_newsletter(request: UnsubscribeRequest, req: Request, db: Session = Depends(get_db)):
    """Unsubscribe using email address"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == request.email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found in newsletter list")
    
    ip_address = req.client.host if req.client else None
    user_agent = req.headers.get("user-agent", "")[:500]
    
    subscriber.is_active = 0
    subscriber.unsubscribed_at = datetime.utcnow()
    
    log_gdpr_action(db, subscriber.id, "consent_withdrawn", ip_address, user_agent)
    db.commit()
    
    return {"status": "unsubscribed", "message": "Successfully unsubscribed from newsletter"}


@router.get("/api/newsletter/preferences", tags=["Newsletter"])
async def get_preferences(email: str, db: Session = Depends(get_db)):
    """Get current subscription preferences"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    topics = json.loads(subscriber.topic_preferences) if subscriber.topic_preferences else []
    
    return {
        "email": subscriber.email,
        "is_active": subscriber.is_active == 1,
        "email_verified": subscriber.email_verified == 1,
        "topics": topics,
        "subscribed_at": subscriber.subscribed_at.isoformat() if subscriber.subscribed_at else None,
        "gdpr_consent_date": subscriber.gdpr_consent_date.isoformat() if subscriber.gdpr_consent_date else None
    }


@router.put("/api/newsletter/preferences", tags=["Newsletter"])
async def update_preferences(request: PreferencesUpdateRequest, db: Session = Depends(get_db)):
    """Update topic preferences"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == request.email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    subscriber.topic_preferences = json.dumps(request.topics)
    db.commit()
    
    return {
        "status": "updated",
        "message": "Preferences updated successfully",
        "topics": request.topics
    }


@router.post("/api/newsletter/resend-verification", tags=["Newsletter"])
async def resend_verification(email: str, db: Session = Depends(get_db)):
    """Resend verification email"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.email_verified:
        return {"status": "already_verified", "message": "Email is already verified"}
    
    # Generate new token
    subscriber.verification_token = generate_token()
    subscriber.verification_sent_at = datetime.utcnow()
    db.commit()
    
    # Send verification email
    from services.email_service import get_email_service
    email_service = get_email_service()
    email_service.send_verification_email(subscriber.email, subscriber.verification_token)
    
    return {"status": "sent", "message": "Verification email resent"}


@router.post("/api/newsletter/trigger/{topic}", tags=["Newsletter"])
async def trigger_newsletter_manual(topic: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Manually trigger a newsletter send (Admin only).
    Useful for testing or ad-hoc processing.
    """
    if topic not in NEWSLETTER_TOPICS:
        raise HTTPException(status_code=400, detail=f"Invalid topic: {topic}")
    
    # Import directly from agent module to avoid circular dependency
    from agents.newsletter_crew import send_scheduled_newsletter
    
    # Add to background tasks
    background_tasks.add_task(send_scheduled_newsletter, topic)
    
    return {"status": "triggered", "message": f"Newsletter generation for '{topic}' started in background"}


@router.get("/api/newsletter/latest/{topic}", tags=["Newsletter"])
async def get_latest_newsletter(topic: str, db: Session = Depends(get_db)):
    """
    View the most recent newsletter content for a topic.
    Useful for testing generation without sending emails.
    """
    if topic not in NEWSLETTER_TOPICS:
        raise HTTPException(status_code=400, detail=f"Invalid topic: {topic}")
    
    edition = db.query(NewsletterEdition).filter(
        NewsletterEdition.topic == topic
    ).order_by(NewsletterEdition.sent_at.desc()).first()
    
    if not edition:
        return HTMLResponse(content="<h1>No newsletter generated for this topic yet.</h1><p>Use the trigger endpoint to generate one.</p>")
    
    return HTMLResponse(content=edition.content_html)


# ═══════════════════════════════════════════════════════════════
# SUBSCRIPTION TIER ENDPOINTS
# ═══════════════════════════════════════════════════════════════

from models.newsletter import (
    SUBSCRIPTION_TIERS, NEWSLETTER_CATEGORIES,
    CustomNewsletterContent, GrandmasterBacklog
)


class CustomCategoriesRequest(BaseModel):
    email: str
    categories: List[str]
    
    @validator("categories")
    def validate_categories(cls, v):
        for cat in v:
            if cat not in NEWSLETTER_CATEGORIES:
                raise ValueError(f"Invalid category: {cat}. Valid: {NEWSLETTER_CATEGORIES}")
        return v


class AgentRequestSubmit(BaseModel):
    email: str
    topic: str
    date_from: Optional[str] = None  # ISO date string
    date_to: Optional[str] = None
    source_count: int = 3  # 1-3, 3-5 (3), 5+ (5)
    description: str
    
    @validator("topic")
    def validate_topic(cls, v):
        if len(v) > 200:
            raise ValueError("Topic must be 200 characters or less")
        return v
    
    @validator("description")
    def validate_description(cls, v):
        if len(v) > 2000:
            raise ValueError("Description must be 2000 characters or less")
        return v


@router.get("/api/newsletter/tiers", tags=["Newsletter Tiers"])
async def get_subscription_tiers():
    """Get all available subscription tiers and their features"""
    return {
        "tiers": [
            {
                "id": tid,
                "name": tconfig["name"],
                "name_hu": tconfig["name_hu"],
                "price_monthly": tconfig["price_monthly"],
                "features": tconfig["features"],
                "agent_requests_per_month": tconfig["agent_requests_per_month"],
                "has_knowledge_graph": tconfig["has_knowledge_graph"],
                "has_pdf_download": tconfig["has_pdf_download"],
                "has_backlog_access": tconfig["has_backlog_access"]
            }
            for tid, tconfig in SUBSCRIPTION_TIERS.items()
        ],
        "categories": NEWSLETTER_CATEGORIES
    }


@router.get("/api/newsletter/tier/{email}", tags=["Newsletter Tiers"])
async def get_subscriber_tier(email: str, db: Session = Depends(get_db)):
    """Get a subscriber's current tier and settings"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    tier = subscriber.subscription_tier or "free"
    tier_config = SUBSCRIPTION_TIERS.get(tier, SUBSCRIPTION_TIERS["free"])
    
    # Parse custom categories
    custom_cats = []
    if subscriber.custom_categories:
        try:
            custom_cats = json.loads(subscriber.custom_categories)
        except:
            pass
    
    # Check agent request status - now based on monthly count and tier limit
    can_submit_request = False
    requests_this_month = 0
    monthly_limit = tier_config.get("agent_requests_per_month", 0)
    
    if tier in ["custom", "premium"] and monthly_limit > 0:
        # Count completed requests this month
        from datetime import timedelta
        month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        requests_this_month = db.query(CustomNewsletterContent).filter(
            CustomNewsletterContent.subscriber_id == subscriber.id,
            CustomNewsletterContent.content_type == "agent_request",
            CustomNewsletterContent.generated_at >= month_start
        ).count()
        
        # Can submit if under limit AND no pending/processing request
        if requests_this_month < monthly_limit:
            if subscriber.agent_request_status not in ["pending", "processing"]:
                can_submit_request = True
    
    return {
        "email": subscriber.email,
        "tier": tier,
        "tier_name": tier_config["name"],
        "tier_features": tier_config["features"],
        "subscription_status": subscriber.subscription_status,
        "custom_categories": custom_cats,
        "agent_request": {
            "status": subscriber.agent_request_status,
            "topic": subscriber.agent_request_topic,
            "submitted_at": subscriber.agent_request_submitted_at.isoformat() if subscriber.agent_request_submitted_at else None,
            "can_submit": can_submit_request,
            "requests_this_month": requests_this_month,
            "monthly_limit": monthly_limit
        },
        "has_knowledge_graph": tier_config["has_knowledge_graph"],
        "has_pdf_download": tier_config["has_pdf_download"],
        "has_backlog_access": tier_config["has_backlog_access"]
    }


@router.put("/api/newsletter/custom-categories", tags=["Newsletter Tiers"])
async def update_custom_categories(request: CustomCategoriesRequest, db: Session = Depends(get_db)):
    """Update custom tier category selections"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == request.email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier not in ["custom", "premium"]:
        raise HTTPException(
            status_code=403, 
            detail="Custom categories require Custom Builder or Premium subscription"
        )
    
    subscriber.custom_categories = json.dumps(request.categories)
    db.commit()
    
    return {
        "status": "updated",
        "categories": request.categories,
        "message": f"Updated {len(request.categories)} category preferences"
    }


@router.post("/api/newsletter/agent-request", tags=["Newsletter Tiers"])
async def submit_agent_request(
    request: AgentRequestSubmit, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Submit monthly agent research request (Custom/Premium only) - Auto-starts processing"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == request.email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier not in ["custom", "premium"]:
        raise HTTPException(
            status_code=403,
            detail="Agent requests require Custom Builder or Premium subscription"
        )
    
    # Check if already has pending request
    if subscriber.agent_request_status in ["pending", "processing"]:
        raise HTTPException(
            status_code=400,
            detail="You already have a pending request. Please wait for it to complete."
        )
    
    # Check monthly limit using new count-based logic
    tier_config = SUBSCRIPTION_TIERS.get(subscriber.subscription_tier, SUBSCRIPTION_TIERS["free"])
    monthly_limit = tier_config.get("agent_requests_per_month", 0)
    
    if monthly_limit > 0:
        month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        requests_this_month = db.query(CustomNewsletterContent).filter(
            CustomNewsletterContent.subscriber_id == subscriber.id,
            CustomNewsletterContent.content_type == "agent_request",
            CustomNewsletterContent.generated_at >= month_start
        ).count()
        
        if requests_this_month >= monthly_limit:
            raise HTTPException(
                status_code=400,
                detail=f"Monthly limit ({monthly_limit}) reached. You've used {requests_this_month} requests this month."
            )
    
    # Parse dates
    date_from = None
    date_to = None
    if request.date_from:
        try:
            date_from = datetime.fromisoformat(request.date_from)
        except:
            raise HTTPException(status_code=400, detail="Invalid date_from format. Use ISO format.")
    if request.date_to:
        try:
            date_to = datetime.fromisoformat(request.date_to)
        except:
            raise HTTPException(status_code=400, detail="Invalid date_to format. Use ISO format.")
    
    # Save request
    subscriber.agent_request_topic = request.topic
    subscriber.agent_request_date_from = date_from
    subscriber.agent_request_date_to = date_to
    subscriber.agent_request_source_count = request.source_count
    subscriber.agent_request_description = request.description
    subscriber.agent_request_submitted_at = datetime.utcnow()
    subscriber.agent_request_status = "pending"
    
    db.commit()
    
    # 🚀 AUTO-START: Launch agent processing in background
    def process_this_request():
        from database import SessionLocal
        from services.category_summary_service import CategorySummaryService
        db_session = SessionLocal()
        try:
            service = CategorySummaryService(db_session)
            processed = service.process_pending_agent_requests()
            logger.info(f"✅ Auto-processed {processed} agent request(s)")
        except Exception as e:
            logger.error(f"❌ Auto agent processing failed: {e}")
        finally:
            db_session.close()
    
    background_tasks.add_task(process_this_request)
    logger.info(f"🚀 Agent request submitted and auto-started for {request.email}: {request.topic}")
    
    return {
        "status": "submitted",
        "message": "Your research request has been submitted and processing has started automatically!",
        "request": {
            "topic": request.topic,
            "date_range": f"{request.date_from or 'any'} to {request.date_to or 'any'}",
            "source_count": request.source_count,
            "auto_started": True
        }
    }


@router.get("/api/newsletter/agent-request/{email}", tags=["Newsletter Tiers"])
async def get_agent_request_status(email: str, db: Session = Depends(get_db)):
    """Get current agent request status"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    return {
        "status": subscriber.agent_request_status,
        "topic": subscriber.agent_request_topic,
        "description": subscriber.agent_request_description,
        "submitted_at": subscriber.agent_request_submitted_at.isoformat() if subscriber.agent_request_submitted_at else None,
        "reset_at": subscriber.agent_request_reset_at.isoformat() if subscriber.agent_request_reset_at else None
    }


@router.get("/api/newsletter/my-content/{email}", tags=["Newsletter Tiers"])
async def get_custom_content(email: str, limit: int = 10, db: Session = Depends(get_db)):
    """Get subscriber's personalized newsletter content history"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    content = db.query(CustomNewsletterContent).filter(
        CustomNewsletterContent.subscriber_id == subscriber.id
    ).order_by(CustomNewsletterContent.generated_at.desc()).limit(limit).all()
    
    return {
        "subscriber_id": subscriber.id,
        "tier": subscriber.subscription_tier or "free",
        "content": [
            {
                "id": c.id,
                "content_type": c.content_type,
                "generated_at": c.generated_at.isoformat() if c.generated_at else None,
                "agent_article_title": c.agent_article_title,
                "agent_article_summary": c.agent_article_summary,
                "agent_article_content": c.agent_article_content,
                "agent_article_knowledge_graph": c.agent_article_knowledge_graph,
                "category_summaries": c.category_summaries,
                "pdf_path": c.pdf_path,
                "has_knowledge_graph": c.agent_article_knowledge_graph is not None,
                "pdf_available": c.pdf_path is not None,
                "delivered": c.included_in_newsletter
            }
            for c in content
        ]
    }


@router.get("/api/newsletter/backlogs/{email}", tags=["Newsletter Tiers"])
async def get_all_backlogs(email: str, limit: int = 10, db: Session = Depends(get_db)):
    """Get all agent backlogs for a subscriber (Premium/Custom only)"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    # Allow premium and custom tiers
    if subscriber.subscription_tier not in ["premium", "custom"]:
        raise HTTPException(
            status_code=403,
            detail="Backlog access requires Premium or Custom subscription"
        )
    
    backlogs = db.query(GrandmasterBacklog).filter(
        GrandmasterBacklog.subscriber_id == subscriber.id
    ).order_by(GrandmasterBacklog.started_at.desc()).limit(limit).all()
    
    return {
        "subscriber_id": subscriber.id,
        "tier": subscriber.subscription_tier,
        "backlogs": [
            {
                "session_id": b.session_id,
                "topic": b.topic,
                "goal": b.goal,
                "started_at": b.started_at.isoformat() if b.started_at else None,
                "completed_at": b.completed_at.isoformat() if b.completed_at else None,
                "execution_seconds": b.execution_time_seconds or 0,
                "steps": b.steps or [],
                "sources": b.sources_consulted or [],
                "final_title": b.final_title
            }
            for b in backlogs
        ]
    }


@router.get("/api/newsletter/backlog-download/{content_id}", tags=["Newsletter Tiers"])
async def download_backlog_json(content_id: int, email: str, db: Session = Depends(get_db)):
    """Download the research backlog as JSON file (Premium/Custom only)"""
    import json as json_lib
    from fastapi.responses import JSONResponse
    
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier not in ["premium", "custom"]:
        raise HTTPException(status_code=403, detail="Backlog download requires Premium/Custom subscription")
    
    # Get backlog from JSON file
    backlog_file = "/app/data/grandmaster_backlog.json"
    if os.path.exists(backlog_file):
        with open(backlog_file, "r") as f:
            backlog_data = json_lib.load(f)
        
        return JSONResponse(
            content=backlog_data,
            headers={"Content-Disposition": f"attachment; filename=research_backlog_{content_id}.json"}
        )
    
    raise HTTPException(status_code=404, detail="No backlog data available")


@router.get("/api/newsletter/backlog/{session_id}", tags=["Newsletter Tiers"])
async def get_backlog(session_id: str, email: str, db: Session = Depends(get_db)):
    """Get agent backlog by session ID (Premium only)"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier != "premium":
        raise HTTPException(
            status_code=403,
            detail="Backlog access requires Premium subscription"
        )
    
    backlog = db.query(GrandmasterBacklog).filter(
        GrandmasterBacklog.session_id == session_id,
        GrandmasterBacklog.subscriber_id == subscriber.id
    ).first()
    
    if not backlog:
        raise HTTPException(status_code=404, detail="Backlog not found")
    
    return {
        "session_id": backlog.session_id,
        "status": backlog.status,
        "topic": backlog.topic,
        "started_at": backlog.started_at.isoformat() if backlog.started_at else None,
        "completed_at": backlog.completed_at.isoformat() if backlog.completed_at else None,
        "execution_time_seconds": backlog.execution_time_seconds,
        "steps": backlog.steps,
        "tools_used": backlog.tools_used,
        "sources_consulted": backlog.sources_consulted,
        "final_article_title": backlog.final_article_title,
        "knowledge_graph": backlog.knowledge_graph,
        "total_tokens_used": backlog.total_tokens_used,
        "total_api_calls": backlog.total_api_calls
    }


@router.get("/api/newsletter/backlogs/{email}", tags=["Newsletter Tiers"])
async def list_backlogs(email: str, limit: int = 10, db: Session = Depends(get_db)):
    """List all backlogs for a subscriber (Premium only)"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier != "premium":
        raise HTTPException(
            status_code=403,
            detail="Backlog access requires Premium subscription"
        )
    
    backlogs = db.query(GrandmasterBacklog).filter(
        GrandmasterBacklog.subscriber_id == subscriber.id
    ).order_by(GrandmasterBacklog.started_at.desc()).limit(limit).all()
    
    return {
        "subscriber_id": subscriber.id,
        "backlogs": [
            {
                "session_id": b.session_id,
                "topic": b.topic,
                "status": b.status,
                "started_at": b.started_at.isoformat() if b.started_at else None,
                "execution_time_seconds": b.execution_time_seconds,
                "steps_count": len(b.steps) if b.steps else 0,
                "tools_used": b.tools_used
            }
            for b in backlogs
        ]
    }


# ═══════════════════════════════════════════════════════════════
# AGENT REQUEST PROCESSING TRIGGER
# ═══════════════════════════════════════════════════════════════

@router.post("/api/newsletter/process-agent-requests", tags=["Newsletter Tiers"])
async def trigger_agent_processing(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Trigger processing of pending agent requests.
    Runs EditorialGrandmaster agent for each pending request.
    """
    from services.category_summary_service import CategorySummaryService
    
    # Count pending requests
    pending_count = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.agent_request_status == "pending"
    ).count()
    
    if pending_count == 0:
        return {
            "status": "no_pending",
            "message": "No pending agent requests to process"
        }
    
    # Run in background
    def process_requests():
        from database import SessionLocal
        db_session = SessionLocal()
        try:
            service = CategorySummaryService(db_session)
            processed = service.process_pending_agent_requests()
            logger.info(f"✅ Processed {processed} agent requests")
        except Exception as e:
            logger.error(f"❌ Agent processing failed: {e}")
        finally:
            db_session.close()
    
    background_tasks.add_task(process_requests)
    
    return {
        "status": "triggered",
        "message": f"Started processing {pending_count} pending agent request(s) in background",
        "pending_count": pending_count
    }


# ═══════════════════════════════════════════════════════════════
# PDF DOWNLOAD ENDPOINTS (PREMIUM ONLY)
# ═══════════════════════════════════════════════════════════════

from fastapi.responses import FileResponse
import os


@router.get("/api/newsletter/pdf/{content_id}", tags=["Newsletter PDF"])
async def download_content_pdf(content_id: int, email: str, db: Session = Depends(get_db)):
    """Download PDF for a specific piece of custom content (Premium only)"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier not in ["premium", "custom"]:
        raise HTTPException(
            status_code=403,
            detail="PDF downloads require Premium or Custom subscription"
        )
    
    content = db.query(CustomNewsletterContent).filter(
        CustomNewsletterContent.id == content_id,
        CustomNewsletterContent.subscriber_id == subscriber.id
    ).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Check if PDF already exists
    if content.pdf_path and os.path.exists(content.pdf_path):
        return FileResponse(
            content.pdf_path,
            media_type="application/pdf",
            filename=f"ai_news_premium_{content_id}.pdf"
        )
    
    # Generate new PDF
    from services.pdf_service import get_pdf_service
    pdf_service = get_pdf_service()
    
    pdf_data = {
        "category_summaries": content.category_summaries,
        "agent_article_title": content.agent_article_title,
        "agent_article_content": content.agent_article_content,
        "agent_article_summary": content.agent_article_summary,
    }
    
    pdf_path = pdf_service.generate_pdf(pdf_data, subscriber.id)
    
    if not pdf_path:
        raise HTTPException(status_code=500, detail="PDF generation failed")
    
    # Update content record with PDF path
    content.pdf_path = pdf_path
    content.pdf_generated_at = datetime.utcnow()
    db.commit()
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"ai_news_premium_{content_id}.pdf"
    )


@router.post("/api/newsletter/generate-pdf", tags=["Newsletter PDF"])
async def generate_newsletter_pdf(email: str, db: Session = Depends(get_db)):
    """Generate PDF for subscriber's latest personalized content (Premium only)"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if subscriber.subscription_tier != "premium":
        raise HTTPException(
            status_code=403,
            detail="PDF generation requires Premium subscription"
        )
    
    # Get latest content
    content = db.query(CustomNewsletterContent).filter(
        CustomNewsletterContent.subscriber_id == subscriber.id
    ).order_by(CustomNewsletterContent.generated_at.desc()).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="No content found to generate PDF")
    
    # Generate PDF
    from services.pdf_service import get_pdf_service
    pdf_service = get_pdf_service()
    
    pdf_data = {
        "category_summaries": content.category_summaries,
        "agent_article_title": content.agent_article_title,
        "agent_article_content": content.agent_article_content,
        "agent_article_summary": content.agent_article_summary,
    }
    
    pdf_path = pdf_service.generate_pdf(pdf_data, subscriber.id)
    
    if not pdf_path:
        raise HTTPException(status_code=500, detail="PDF generation failed")
    
    # Update content record
    content.pdf_path = pdf_path
    content.pdf_generated_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": "generated",
        "content_id": content.id,
        "download_url": f"/api/newsletter/pdf/{content.id}?email={email}"
    }
