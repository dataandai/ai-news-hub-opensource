"""
Subscription Models for Grand Master SaaS Service

Database models for:
- Subscription plans (Basic, Pro, Enterprise)
- User subscriptions (linked to Stripe)
- User-generated articles (Grand Master outputs)
- Invoices (IGIC-compliant for Canary Islands)
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, 
    ForeignKey, Numeric, JSON, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum

from database import Base


# ═══════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════

class SubscriptionStatus(str, Enum):
    """Subscription lifecycle states"""
    ACTIVE = "active"
    TRIALING = "trialing"
    PAST_DUE = "past_due"
    CANCELED = "canceled"
    UNPAID = "unpaid"
    INCOMPLETE = "incomplete"


class UserRole(str, Enum):
    """User roles for access control"""
    ADMIN = "admin"
    USER = "user"
    SUBSCRIBER_BASIC = "subscriber_basic"
    SUBSCRIBER_PRO = "subscriber_pro"
    SUBSCRIBER_ENTERPRISE = "subscriber_enterprise"


class ArticleStatus(str, Enum):
    """Grand Master article generation status"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class InvoiceStatus(str, Enum):
    """Invoice payment status"""
    DRAFT = "draft"
    OPEN = "open"
    PAID = "paid"
    VOID = "void"
    UNCOLLECTIBLE = "uncollectible"


# ═══════════════════════════════════════════════════════════════
# SUBSCRIPTION PLANS
# ═══════════════════════════════════════════════════════════════

class SubscriptionPlan(Base):
    """
    Defines available subscription tiers.
    
    Plans:
    - Basic: €29/month, 5 articles
    - Pro: €99/month, 50 articles
    - Enterprise: €499/month, 500 articles
    """
    __tablename__ = "subscription_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # basic, pro, enterprise
    display_name = Column(String(100), nullable=False)  # "Basic Plan"
    
    # Stripe integration
    stripe_price_id_monthly = Column(String(100), nullable=True)
    stripe_price_id_yearly = Column(String(100), nullable=True)
    stripe_product_id = Column(String(100), nullable=True)
    
    # Pricing (EUR)
    price_monthly = Column(Numeric(10, 2), nullable=False)
    price_yearly = Column(Numeric(10, 2), nullable=True)
    
    # Limits
    article_limit_monthly = Column(Integer, default=5)
    api_requests_per_hour = Column(Integer, default=100)
    
    # Features (JSON for flexibility)
    features = Column(JSON, nullable=True)
    # Example: {"custom_topics": true, "priority_queue": true, "api_access": true}
    
    # Status
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)  # For highlighting on pricing page
    sort_order = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="plan")
    
    def __repr__(self):
        return f"<SubscriptionPlan(name={self.name}, price={self.price_monthly}€)>"


# ═══════════════════════════════════════════════════════════════
# USER SUBSCRIPTIONS
# ═══════════════════════════════════════════════════════════════

class Subscription(Base):
    """
    User's active subscription.
    Synced with Stripe via webhooks.
    """
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # User relationship
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    plan_id = Column(Integer, ForeignKey("subscription_plans.id"), nullable=False)
    
    # Stripe integration
    stripe_subscription_id = Column(String(100), unique=True, nullable=True, index=True)
    stripe_customer_id = Column(String(100), nullable=True, index=True)
    
    # Status
    status = Column(String(20), default=SubscriptionStatus.INCOMPLETE.value, index=True)
    
    # Billing period
    current_period_start = Column(DateTime, nullable=True)
    current_period_end = Column(DateTime, nullable=True)
    cancel_at_period_end = Column(Boolean, default=False)
    canceled_at = Column(DateTime, nullable=True)
    
    # Trial
    trial_start = Column(DateTime, nullable=True)
    trial_end = Column(DateTime, nullable=True)
    
    # Usage tracking
    articles_used_this_period = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")
    articles = relationship("UserArticle", back_populates="subscription")
    invoices = relationship("Invoice", back_populates="subscription")
    
    def __repr__(self):
        return f"<Subscription(user_id={self.user_id}, status={self.status})>"
    
    @property
    def is_active(self) -> bool:
        """Check if subscription allows access"""
        return self.status in [
            SubscriptionStatus.ACTIVE.value,
            SubscriptionStatus.TRIALING.value
        ]
    
    @property
    def articles_remaining(self) -> int:
        """Calculate remaining articles for this period"""
        if not self.plan:
            return 0
        return max(0, self.plan.article_limit_monthly - self.articles_used_this_period)


# ═══════════════════════════════════════════════════════════════
# USER ARTICLES (Grand Master Outputs)
# ═══════════════════════════════════════════════════════════════

class UserArticle(Base):
    """
    User's generated Grand Master articles.
    Tracks usage, execution time, and links to stored article.
    """
    __tablename__ = "user_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Ownership
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=True)
    
    # Link to generated article (stored in articles table)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)
    
    # Request details
    topic = Column(String(500), nullable=False)
    goal = Column(Text, nullable=True)
    custom_sources = Column(JSON, nullable=True)  # List of custom source URLs
    
    # Status
    status = Column(String(20), default=ArticleStatus.QUEUED.value, index=True)
    error_message = Column(Text, nullable=True)
    
    # Metrics
    tokens_used = Column(Integer, default=0)
    execution_time_seconds = Column(Integer, default=0)
    
    # Job queue reference
    job_id = Column(String(100), nullable=True, index=True)  # ARQ job ID
    
    # Timestamps
    queued_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="articles")
    
    def __repr__(self):
        return f"<UserArticle(topic={self.topic[:30]}..., status={self.status})>"


# ═══════════════════════════════════════════════════════════════
# INVOICES (Canary Islands IGIC Compliant)
# ═══════════════════════════════════════════════════════════════

class Invoice(Base):
    """
    IGIC-compliant invoices for Canary Islands.
    
    Requirements:
    - Sequential numbering (YYYY-XXXXX)
    - NIF included
    - IGIC 7% (when applicable)
    """
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Ownership
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=True)
    
    # Stripe reference
    stripe_invoice_id = Column(String(100), unique=True, nullable=True, index=True)
    
    # Invoice identification
    invoice_number = Column(String(20), unique=True, nullable=False)  # Format: 2025-00001
    
    # Amounts (EUR)
    amount_subtotal = Column(Numeric(10, 2), nullable=False)
    amount_tax = Column(Numeric(10, 2), default=0)  # IGIC 7%
    amount_total = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="EUR")
    
    # Tax info
    tax_rate = Column(Numeric(5, 4), default=0)  # 0.07 for IGIC 7%
    tax_exempt = Column(Boolean, default=True)  # True if under threshold
    tax_exempt_reason = Column(String(200), nullable=True)
    
    # Status
    status = Column(String(20), default=InvoiceStatus.DRAFT.value, index=True)
    
    # PDF storage
    pdf_url = Column(Text, nullable=True)
    pdf_generated_at = Column(DateTime, nullable=True)
    
    # Email delivery
    sent_to_email = Column(String(255), nullable=True)
    sent_at = Column(DateTime, nullable=True)
    
    # Period covered
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)
    
    # Customer details (snapshot at invoice time)
    customer_name = Column(String(200), nullable=True)
    customer_email = Column(String(255), nullable=True)
    customer_address = Column(Text, nullable=True)
    customer_nif = Column(String(20), nullable=True)  # For B2B
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)
    voided_at = Column(DateTime, nullable=True)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="invoices")
    
    def __repr__(self):
        return f"<Invoice({self.invoice_number}, {self.amount_total}€, {self.status})>"
    
    @classmethod
    def generate_invoice_number(cls, year: int, sequence: int) -> str:
        """Generate sequential invoice number"""
        return f"{year}-{sequence:05d}"
