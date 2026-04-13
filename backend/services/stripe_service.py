"""
Stripe Payment Service

Handles Stripe Checkout, webhook processing, and subscription management.
"""
import stripe
import os
from typing import Optional, Dict, Any
from datetime import datetime

# Initialize Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


class StripeService:
    """Service for Stripe payment operations"""
    
    def __init__(self):
        self.secret_key = os.getenv("STRIPE_SECRET_KEY")
        self.publishable_key = os.getenv("STRIPE_PUBLISHABLE_KEY")
        self.webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        
        # URLs for redirect
        self.success_url = os.getenv(
            "STRIPE_SUCCESS_URL", 
            "http://localhost:3000/subscription/success"
        )
        self.cancel_url = os.getenv(
            "STRIPE_CANCEL_URL", 
            "http://localhost:3000/pricing"
        )
        
        if not self.secret_key:
            print("⚠️ STRIPE_SECRET_KEY not configured")
        else:
            stripe.api_key = self.secret_key
            print("✅ Stripe initialized")
    
    async def create_checkout_session(
        self,
        price_id: str,
        user_id: int,
        user_email: str,
        success_url: Optional[str] = None,
        cancel_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a Stripe Checkout Session for subscription.
        
        Args:
            price_id: Stripe Price ID (e.g., price_1SbL630k5j9nBgmle4yb7BUw)
            user_id: Internal user ID for metadata
            user_email: User's email for Stripe customer
            success_url: Override success redirect URL
            cancel_url: Override cancel redirect URL
            
        Returns:
            Dict with checkout_url and session_id
        """
        if not self.secret_key:
            raise ValueError("Stripe not configured")
        
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                mode="subscription",
                line_items=[{
                    "price": price_id,
                    "quantity": 1,
                }],
                customer_email=user_email,
                metadata={
                    "user_id": str(user_id),
                },
                success_url=success_url or f"{self.success_url}?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=cancel_url or self.cancel_url,
                # Tax settings for Canary Islands
                automatic_tax={"enabled": True},
                # Allow promotion codes
                allow_promotion_codes=True,
            )
            
            print(f"✅ Checkout session created: {session.id}")
            
            return {
                "checkout_url": session.url,
                "session_id": session.id
            }
            
        except stripe.error.StripeError as e:
            print(f"❌ Stripe error: {e}")
            raise ValueError(f"Payment error: {str(e)}")
    
    async def create_customer_portal_session(
        self,
        customer_id: str,
        return_url: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Create a Customer Portal session for managing subscription.
        
        Args:
            customer_id: Stripe Customer ID
            return_url: URL to return after portal session
            
        Returns:
            Dict with portal_url
        """
        if not self.secret_key:
            raise ValueError("Stripe not configured")
        
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url or self.success_url,
            )
            
            return {"portal_url": session.url}
            
        except stripe.error.StripeError as e:
            print(f"❌ Stripe portal error: {e}")
            raise ValueError(f"Portal error: {str(e)}")
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str
    ) -> Optional[Dict[str, Any]]:
        """
        Verify Stripe webhook signature and return event.
        
        Args:
            payload: Raw request body
            signature: Stripe-Signature header
            
        Returns:
            Stripe event dict if valid, None if invalid
        """
        if not self.webhook_secret:
            print("⚠️ STRIPE_WEBHOOK_SECRET not configured")
            return None
        
        try:
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            return event
        except stripe.error.SignatureVerificationError as e:
            print(f"❌ Webhook signature verification failed: {e}")
            return None
    
    async def cancel_subscription(
        self,
        subscription_id: str,
        at_period_end: bool = True
    ) -> Dict[str, Any]:
        """
        Cancel a subscription.
        
        Args:
            subscription_id: Stripe Subscription ID
            at_period_end: If True, cancel at end of billing period
            
        Returns:
            Updated subscription data
        """
        if not self.secret_key:
            raise ValueError("Stripe not configured")
        
        try:
            if at_period_end:
                subscription = stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            else:
                subscription = stripe.Subscription.delete(subscription_id)
            
            return {
                "id": subscription.id,
                "status": subscription.status,
                "cancel_at_period_end": subscription.cancel_at_period_end,
                "current_period_end": datetime.fromtimestamp(
                    subscription.current_period_end
                ).isoformat()
            }
            
        except stripe.error.StripeError as e:
            print(f"❌ Cancel subscription error: {e}")
            raise ValueError(f"Cancel error: {str(e)}")
    
    async def get_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Get subscription details from Stripe"""
        if not self.secret_key:
            raise ValueError("Stripe not configured")
        
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            
            return {
                "id": subscription.id,
                "status": subscription.status,
                "current_period_start": datetime.fromtimestamp(
                    subscription.current_period_start
                ).isoformat(),
                "current_period_end": datetime.fromtimestamp(
                    subscription.current_period_end
                ).isoformat(),
                "cancel_at_period_end": subscription.cancel_at_period_end,
                "customer": subscription.customer,
            }
            
        except stripe.error.StripeError as e:
            print(f"❌ Get subscription error: {e}")
            raise ValueError(f"Subscription error: {str(e)}")


# Singleton instance
_stripe_service: Optional[StripeService] = None


def get_stripe_service() -> StripeService:
    """Get or create Stripe service instance"""
    global _stripe_service
    if _stripe_service is None:
        _stripe_service = StripeService()
    return _stripe_service
