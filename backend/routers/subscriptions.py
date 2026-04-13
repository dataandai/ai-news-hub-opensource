"""
Subscription API Router
Handles subscription plans, checkout, and subscription management.

Endpoints:
- GET /api/subscriptions/plans - List available plans
- POST /api/subscriptions/checkout - Create Stripe checkout session
- POST /api/subscriptions/webhook - Stripe webhook handler
- GET /api/subscriptions/me - Get current user subscription
- POST /api/subscriptions/cancel - Cancel subscription
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
import os

from database import get_db
from auth import get_current_user
from models.subscription_models import (
    SubscriptionPlan, Subscription, SubscriptionStatus, UserRole
)
from services.stripe_service import get_stripe_service

router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions"])


# ═══════════════════════════════════════════════════════════════
# PYDANTIC SCHEMAS
# ═══════════════════════════════════════════════════════════════

class PlanFeatures(BaseModel):
    custom_topics: bool = True
    priority_queue: bool = False
    api_access: bool = False
    support: str = "email"
    custom_sources: bool = False


class PlanResponse(BaseModel):
    id: int
    name: str
    display_name: str
    price_monthly: float
    price_yearly: Optional[float]
    article_limit_monthly: int
    features: Optional[dict]
    is_featured: bool
    
    class Config:
        from_attributes = True


class SubscriptionResponse(BaseModel):
    id: int
    plan_name: str
    status: str
    current_period_end: Optional[datetime]
    cancel_at_period_end: bool
    articles_used: int
    articles_remaining: int
    
    class Config:
        from_attributes = True


class CheckoutRequest(BaseModel):
    plan_id: int
    billing_cycle: str = "monthly"  # monthly or yearly
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


class CheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str


# ═══════════════════════════════════════════════════════════════
# PUBLIC ENDPOINTS (No auth required)
# ═══════════════════════════════════════════════════════════════

@router.get("/plans", response_model=List[PlanResponse])
async def get_subscription_plans(db: Session = Depends(get_db)):
    """
    Get all active subscription plans.
    Public endpoint for pricing page.
    """
    plans = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.is_active == True
    ).order_by(SubscriptionPlan.sort_order).all()
    
    return [
        PlanResponse(
            id=plan.id,
            name=plan.name,
            display_name=plan.display_name,
            price_monthly=float(plan.price_monthly),
            price_yearly=float(plan.price_yearly) if plan.price_yearly else None,
            article_limit_monthly=plan.article_limit_monthly,
            features=plan.features,
            is_featured=plan.is_featured
        )
        for plan in plans
    ]


# ═══════════════════════════════════════════════════════════════
# AUTHENTICATED ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/me", response_model=Optional[SubscriptionResponse])
async def get_current_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the current user's active subscription.
    Returns null if no subscription.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status.in_([
            SubscriptionStatus.ACTIVE.value,
            SubscriptionStatus.TRIALING.value,
            SubscriptionStatus.PAST_DUE.value
        ])
    ).first()
    
    if not subscription:
        return None
    
    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == subscription.plan_id
    ).first()
    
    articles_remaining = 0
    if plan:
        articles_remaining = max(0, plan.article_limit_monthly - subscription.articles_used_this_period)
    
    return SubscriptionResponse(
        id=subscription.id,
        plan_name=plan.display_name if plan else "Unknown",
        status=subscription.status,
        current_period_end=subscription.current_period_end,
        cancel_at_period_end=subscription.cancel_at_period_end,
        articles_used=subscription.articles_used_this_period,
        articles_remaining=articles_remaining
    )


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout_session(
    request: CheckoutRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a Stripe checkout session for subscription.
    Returns URL to redirect user to Stripe Checkout.
    """
    # Get the plan
    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == request.plan_id
    ).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    if not plan.is_active:
        raise HTTPException(status_code=400, detail="Plan is not available")
    
    # Get Stripe price ID based on billing cycle
    if request.billing_cycle == "yearly" and plan.stripe_price_id_yearly:
        price_id = plan.stripe_price_id_yearly
    else:
        price_id = plan.stripe_price_id_monthly
    
    if not price_id:
        raise HTTPException(
            status_code=400, 
            detail="Stripe not configured for this plan. Please contact support."
        )
    
    # Get user email
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    user_email = current_user.email if hasattr(current_user, 'email') else current_user.get('email', '')
    
    # Create Stripe Checkout session
    try:
        stripe_service = get_stripe_service()
        result = await stripe_service.create_checkout_session(
            price_id=price_id,
            user_id=user_id,
            user_email=user_email,
            success_url=request.success_url,
            cancel_url=request.cancel_url
        )
        
        return CheckoutResponse(
            checkout_url=result["checkout_url"],
            session_id=result["session_id"]
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Checkout error: {e}")
        raise HTTPException(status_code=500, detail="Payment processing error")


@router.post("/cancel")
async def cancel_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cancel the current subscription at period end.
    User keeps access until the end of their billing period.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status == SubscriptionStatus.ACTIVE.value
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription found")
    
    # Mark for cancellation at period end
    subscription.cancel_at_period_end = True
    subscription.canceled_at = datetime.utcnow()
    db.commit()
    
    return {
        "message": "Subscription will be canceled at the end of the billing period",
        "cancel_at": subscription.current_period_end
    }


@router.get("/portal")
async def get_customer_portal(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get Stripe Customer Portal URL for managing payment methods.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id
    ).first()
    
    if not subscription or not subscription.stripe_customer_id:
        raise HTTPException(
            status_code=404, 
            detail="No subscription found. Please subscribe first."
        )
    
    # Create Customer Portal session
    try:
        stripe_service = get_stripe_service()
        result = await stripe_service.create_customer_portal_session(
            customer_id=subscription.stripe_customer_id
        )
        
        return {"portal_url": result["portal_url"]}
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ═══════════════════════════════════════════════════════════════
# WEBHOOK ENDPOINT (Stripe)
# ═══════════════════════════════════════════════════════════════

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="Stripe-Signature"),
    db: Session = Depends(get_db)
):
    """
    Handle Stripe webhook events.
    
    Events handled:
    - checkout.session.completed
    - invoice.paid
    - invoice.payment_failed
    - customer.subscription.updated
    - customer.subscription.deleted
    """
    # Get webhook secret from environment
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
    
    if not webhook_secret:
        print("⚠️ STRIPE_WEBHOOK_SECRET not configured")
        raise HTTPException(status_code=500, detail="Webhook not configured")
    
    # Get raw body for signature verification
    payload = await request.body()
    
    # Verify webhook signature
    stripe_service = get_stripe_service()
    event = stripe_service.verify_webhook_signature(payload, stripe_signature)
    
    if not event:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")
    
    event_type = event.get("type")
    data = event.get("data", {}).get("object", {})
    
    print(f"📥 Stripe webhook: {event_type}")
    
    # Handle checkout completed
    if event_type == "checkout.session.completed":
        # Safe user_id extraction - handle 'None' string, None, or missing values
        raw_user_id = data.get("metadata", {}).get("user_id")
        try:
            user_id = int(raw_user_id) if raw_user_id and raw_user_id != 'None' else 0
        except (ValueError, TypeError):
            user_id = 0
            print(f"⚠️ Invalid user_id in webhook metadata: {raw_user_id}")
        subscription_id = data.get("subscription")
        customer_id = data.get("customer")
        
        if user_id and subscription_id:
            # Get plan from price
            plan = db.query(SubscriptionPlan).filter(
                SubscriptionPlan.stripe_price_id_monthly == data.get("line_items", {}).get("data", [{}])[0].get("price", {}).get("id")
            ).first()
            
            # Create subscription record
            new_sub = Subscription(
                user_id=user_id,
                plan_id=plan.id if plan else 1,
                stripe_subscription_id=subscription_id,
                stripe_customer_id=customer_id,
                status=SubscriptionStatus.ACTIVE.value,
                current_period_start=datetime.utcnow(),
                articles_used_this_period=0
            )
            db.add(new_sub)
            db.commit()
            print(f"✅ Subscription created for user {user_id}")
    
    # Handle subscription updated
    elif event_type == "customer.subscription.updated":
        sub = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == data.get("id")
        ).first()
        
        if sub:
            sub.status = data.get("status", sub.status)
            sub.cancel_at_period_end = data.get("cancel_at_period_end", False)
            if data.get("current_period_end"):
                from datetime import datetime
                sub.current_period_end = datetime.fromtimestamp(data["current_period_end"])
            db.commit()
            print(f"✅ Subscription {sub.id} updated")
    
    # Handle subscription deleted
    elif event_type == "customer.subscription.deleted":
        sub = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == data.get("id")
        ).first()
        
        if sub:
            sub.status = SubscriptionStatus.CANCELED.value
            sub.canceled_at = datetime.utcnow()
            db.commit()
            print(f"✅ Subscription {sub.id} canceled")
    
    # Handle invoice paid (reset usage counter)
    elif event_type == "invoice.paid":
        subscription_id = data.get("subscription")
        sub = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if sub:
            sub.articles_used_this_period = 0
            if data.get("period_end"):
                sub.current_period_end = datetime.fromtimestamp(data["period_end"])
            db.commit()
            print(f"✅ Usage reset for subscription {sub.id}")
    
    return {"status": "received"}


# ═══════════════════════════════════════════════════════════════
# USAGE TRACKING HELPERS
# ═══════════════════════════════════════════════════════════════

async def check_subscription_limit(user_id: int, db: Session) -> tuple[bool, str]:
    """
    Check if user has remaining article credits.
    Returns (can_generate, message)
    """
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status.in_([
            SubscriptionStatus.ACTIVE.value,
            SubscriptionStatus.TRIALING.value
        ])
    ).first()
    
    if not subscription:
        return False, "No active subscription. Please subscribe to generate articles."
    
    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == subscription.plan_id
    ).first()
    
    if not plan:
        return False, "Invalid subscription plan."
    
    if subscription.articles_used_this_period >= plan.article_limit_monthly:
        return False, f"Monthly limit reached ({plan.article_limit_monthly} articles). Upgrade your plan or wait for next billing cycle."
    
    return True, f"You have {plan.article_limit_monthly - subscription.articles_used_this_period} articles remaining this month."


async def increment_usage(user_id: int, db: Session) -> bool:
    """
    Increment article usage count for user's subscription.
    Returns True if successful.
    """
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status.in_([
            SubscriptionStatus.ACTIVE.value,
            SubscriptionStatus.TRIALING.value
        ])
    ).first()
    
    if not subscription:
        return False
    
    subscription.articles_used_this_period += 1
    db.commit()
    
    print(f"📊 Usage incremented for user {user_id}: {subscription.articles_used_this_period} articles")
    return True
