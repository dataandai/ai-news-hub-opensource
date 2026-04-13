"""
Newsletter Subscription Router

Stripe integration for newsletter subscription tiers:
- Custom Builder (€4.99/month)
- Grand Master Premium (€9.99/month)

Price IDs are configured via environment variables so they can be set
after Stripe dashboard setup is complete.
"""
import os
import logging
from datetime import datetime
from typing import Optional

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, NewsletterSubscriber
from models.newsletter import SUBSCRIPTION_TIERS
from auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

# ═══════════════════════════════════════════════════════════════
# STRIPE CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Configure Stripe API key
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

# Newsletter tier price IDs (set these after creating products in Stripe dashboard)
NEWSLETTER_PRICE_IDS = {
    "custom": os.getenv("STRIPE_NEWSLETTER_CUSTOM_PRICE_ID", ""),  # €4.99/month
    "premium": os.getenv("STRIPE_NEWSLETTER_PREMIUM_PRICE_ID", ""),  # €9.99/month
}

# Reverse lookup: price_id -> tier
PRICE_ID_TO_TIER = {v: k for k, v in NEWSLETTER_PRICE_IDS.items() if v}


# ═══════════════════════════════════════════════════════════════
# PYDANTIC SCHEMAS
# ═══════════════════════════════════════════════════════════════

class NewsletterCheckoutRequest(BaseModel):
    tier: str  # "custom" or "premium"
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


class NewsletterCheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str


# ═══════════════════════════════════════════════════════════════
# PUBLIC ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/api/newsletter-subscription/tiers", tags=["Newsletter Subscription"])
async def get_newsletter_tiers():
    """Get available newsletter subscription tiers with pricing"""
    return {
        "tiers": [
            {
                "id": "custom",
                "name": SUBSCRIPTION_TIERS["custom"]["name"],
                "name_hu": SUBSCRIPTION_TIERS["custom"]["name_hu"],
                "price_monthly": SUBSCRIPTION_TIERS["custom"]["price_monthly"] / 100,  # Convert cents to euros
                "price_display": "€4.99/month",
                "features": SUBSCRIPTION_TIERS["custom"]["features"],
                "stripe_configured": bool(NEWSLETTER_PRICE_IDS.get("custom")),
            },
            {
                "id": "premium",
                "name": SUBSCRIPTION_TIERS["premium"]["name"],
                "name_hu": SUBSCRIPTION_TIERS["premium"]["name_hu"],
                "price_monthly": SUBSCRIPTION_TIERS["premium"]["price_monthly"] / 100,
                "price_display": "€9.99/month",
                "features": SUBSCRIPTION_TIERS["premium"]["features"],
                "stripe_configured": bool(NEWSLETTER_PRICE_IDS.get("premium")),
            }
        ],
        "free_tier": {
            "id": "free",
            "name": SUBSCRIPTION_TIERS["free"]["name"],
            "features": SUBSCRIPTION_TIERS["free"]["features"],
        }
    }


# ═══════════════════════════════════════════════════════════════
# AUTHENTICATED ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.post("/api/newsletter-subscription/checkout", tags=["Newsletter Subscription"])
async def create_newsletter_checkout(
    request: NewsletterCheckoutRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a Stripe checkout session for newsletter subscription upgrade.
    Returns URL to redirect user to Stripe Checkout.
    """
    if request.tier not in ["custom", "premium"]:
        raise HTTPException(status_code=400, detail="Invalid tier. Must be 'custom' or 'premium'")
    
    price_id = NEWSLETTER_PRICE_IDS.get(request.tier)
    if not price_id:
        raise HTTPException(
            status_code=503,
            detail=f"Stripe not configured for '{request.tier}' tier. Please set STRIPE_NEWSLETTER_{request.tier.upper()}_PRICE_ID environment variable."
        )
    
    # Get or create subscriber
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == current_user.email
    ).first()
    
    if not subscriber:
        # Create subscriber record
        from secrets import token_urlsafe
        subscriber = NewsletterSubscriber(
            email=current_user.email,
            user_id=current_user.id,
            is_active=1,
            gdpr_consent=1,
            gdpr_consent_date=datetime.utcnow(),
            unsubscribe_token=token_urlsafe(32),
            email_verified=1,  # Already verified via user account
            verified_at=datetime.utcnow()
        )
        db.add(subscriber)
        db.commit()
    
    # Check if already has this tier
    if subscriber.subscription_tier == request.tier and subscriber.subscription_status == "active":
        raise HTTPException(status_code=400, detail=f"Already subscribed to {request.tier} tier")
    
    # Create or get Stripe customer
    if not subscriber.stripe_customer_id:
        customer = stripe.Customer.create(
            email=current_user.email,
            metadata={
                "subscriber_id": str(subscriber.id),
                "user_id": str(current_user.id)
            }
        )
        subscriber.stripe_customer_id = customer.id
        db.commit()
    
    # Create checkout session
    success_url = request.success_url or f"https://theainewshub.com/newsletter/settings?success=true"
    cancel_url = request.cancel_url or f"https://theainewshub.com/pricing?canceled=true"
    
    try:
        session = stripe.checkout.Session.create(
            customer=subscriber.stripe_customer_id,
            payment_method_types=["card"],
            line_items=[{
                "price": price_id,
                "quantity": 1,
            }],
            mode="subscription",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                "subscriber_id": str(subscriber.id),
                "tier": request.tier,
                "type": "newsletter_subscription"
            }
        )
        
        return NewsletterCheckoutResponse(
            checkout_url=session.url,
            session_id=session.id
        )
        
    except stripe.error.StripeError as e:
        logger.error(f"Stripe error: {e}")
        raise HTTPException(status_code=500, detail="Failed to create checkout session")


@router.get("/api/newsletter-subscription/status", tags=["Newsletter Subscription"])
async def get_newsletter_subscription_status(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current newsletter subscription status for logged-in user"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == current_user.email
    ).first()
    
    if not subscriber:
        return {
            "tier": "free",
            "status": "none",
            "can_upgrade": True
        }
    
    tier = subscriber.subscription_tier or "free"
    tier_config = SUBSCRIPTION_TIERS.get(tier, SUBSCRIPTION_TIERS["free"])
    
    return {
        "tier": tier,
        "tier_name": tier_config["name"],
        "status": subscriber.subscription_status or "none",
        "stripe_subscription_id": subscriber.stripe_subscription_id,
        "subscription_started_at": subscriber.subscription_started_at.isoformat() if subscriber.subscription_started_at else None,
        "subscription_ends_at": subscriber.subscription_ends_at.isoformat() if subscriber.subscription_ends_at else None,
        "features": tier_config["features"],
        "can_upgrade": tier != "premium"
    }


@router.post("/api/newsletter-subscription/cancel", tags=["Newsletter Subscription"])
async def cancel_newsletter_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel newsletter subscription at period end"""
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == current_user.email
    ).first()
    
    if not subscriber or not subscriber.stripe_subscription_id:
        raise HTTPException(status_code=404, detail="No active subscription found")
    
    try:
        # Cancel at period end (user keeps access until end of billing period)
        stripe.Subscription.modify(
            subscriber.stripe_subscription_id,
            cancel_at_period_end=True
        )
        
        subscriber.subscription_status = "canceled"
        db.commit()
        
        return {
            "status": "canceled",
            "message": "Subscription will be canceled at the end of the current billing period"
        }
        
    except stripe.error.StripeError as e:
        logger.error(f"Stripe cancellation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to cancel subscription")


# ═══════════════════════════════════════════════════════════════
# WEBHOOK HANDLER
# ═══════════════════════════════════════════════════════════════

@router.post("/api/newsletter-subscription/webhook", tags=["Newsletter Subscription"])
async def newsletter_stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="Stripe-Signature"),
    db: Session = Depends(get_db)
):
    """
    Handle Stripe webhook events for newsletter subscriptions.
    
    Events handled:
    - checkout.session.completed (new subscription)
    - customer.subscription.updated (tier change, renewal)
    - customer.subscription.deleted (cancellation)
    - invoice.paid (successful payment)
    - invoice.payment_failed (failed payment)
    """
    if not STRIPE_WEBHOOK_SECRET:
        logger.warning("Stripe webhook secret not configured")
        raise HTTPException(status_code=500, detail="Webhook not configured")
    
    payload = await request.body()
    
    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, STRIPE_WEBHOOK_SECRET
        )
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    logger.info(f"📧 Newsletter webhook received: {event.type}")
    
    try:
        if event.type == "checkout.session.completed":
            session = event.data.object
            
            # Check if this is a newsletter subscription
            if session.metadata.get("type") != "newsletter_subscription":
                return {"status": "ignored", "reason": "Not a newsletter subscription"}
            
            subscriber_id = session.metadata.get("subscriber_id")
            tier = session.metadata.get("tier")
            
            if subscriber_id and tier:
                subscriber = db.query(NewsletterSubscriber).filter(
                    NewsletterSubscriber.id == int(subscriber_id)
                ).first()
                
                if subscriber:
                    subscriber.subscription_tier = tier
                    subscriber.stripe_subscription_id = session.subscription
                    subscriber.subscription_status = "active"
                    subscriber.subscription_started_at = datetime.utcnow()
                    db.commit()
                    logger.info(f"✅ Activated {tier} tier for subscriber {subscriber_id}")
        
        elif event.type == "customer.subscription.updated":
            subscription = event.data.object
            
            # Find subscriber by stripe subscription ID
            subscriber = db.query(NewsletterSubscriber).filter(
                NewsletterSubscriber.stripe_subscription_id == subscription.id
            ).first()
            
            if subscriber:
                # Update status
                subscriber.subscription_status = subscription.status
                
                # Handle tier change if price changed
                if subscription.items.data:
                    price_id = subscription.items.data[0].price.id
                    new_tier = PRICE_ID_TO_TIER.get(price_id)
                    if new_tier and new_tier != subscriber.subscription_tier:
                        subscriber.subscription_tier = new_tier
                        logger.info(f"✅ Tier changed to {new_tier} for subscriber {subscriber.id}")
                
                db.commit()
        
        elif event.type == "customer.subscription.deleted":
            subscription = event.data.object
            
            subscriber = db.query(NewsletterSubscriber).filter(
                NewsletterSubscriber.stripe_subscription_id == subscription.id
            ).first()
            
            if subscriber:
                subscriber.subscription_tier = "free"
                subscriber.subscription_status = "canceled"
                subscriber.stripe_subscription_id = None
                subscriber.subscription_ends_at = datetime.utcnow()
                db.commit()
                logger.info(f"✅ Subscription ended for subscriber {subscriber.id}")
        
        elif event.type == "invoice.paid":
            invoice = event.data.object
            
            if invoice.subscription:
                subscriber = db.query(NewsletterSubscriber).filter(
                    NewsletterSubscriber.stripe_subscription_id == invoice.subscription
                ).first()
                
                if subscriber:
                    subscriber.subscription_status = "active"
                    db.commit()
        
        elif event.type == "invoice.payment_failed":
            invoice = event.data.object
            
            if invoice.subscription:
                subscriber = db.query(NewsletterSubscriber).filter(
                    NewsletterSubscriber.stripe_subscription_id == invoice.subscription
                ).first()
                
                if subscriber:
                    subscriber.subscription_status = "past_due"
                    db.commit()
                    logger.warning(f"⚠️ Payment failed for subscriber {subscriber.id}")
        
        return {"status": "processed", "event_type": event.type}
        
    except Exception as e:
        logger.error(f"Webhook processing error: {e}")
        raise HTTPException(status_code=500, detail="Webhook processing failed")
