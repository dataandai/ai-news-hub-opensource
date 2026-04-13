"""
Newsletter Models

Extended models for newsletter functionality:
- NewsletterSubscriber: Enhanced with GDPR, topics, verification
- NewsletterEdition: Track sent newsletters
- NewsletterSendLog: Individual send tracking
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import secrets

from database import Base


class NewsletterEdition(Base):
    """Tracks sent newsletter editions"""
    __tablename__ = "newsletter_editions"
    
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(50), index=True, nullable=False)  # ai_tech, general_ai, ai_human
    subject = Column(String(200), nullable=False)
    content_html = Column(Text, nullable=False)
    content_text = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    recipient_count = Column(Integer, default=0)
    open_count = Column(Integer, default=0)
    click_count = Column(Integer, default=0)
    
    # Relationship to send logs
    send_logs = relationship("NewsletterSendLog", back_populates="edition", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<NewsletterEdition(topic={self.topic}, sent={self.sent_at})>"


class NewsletterSendLog(Base):
    """Individual email send tracking for analytics"""
    __tablename__ = "newsletter_send_log"
    
    id = Column(Integer, primary_key=True, index=True)
    edition_id = Column(Integer, ForeignKey("newsletter_editions.id", ondelete="CASCADE"), index=True)
    subscriber_id = Column(Integer, ForeignKey("newsletter_subscribers.id", ondelete="CASCADE"), index=True)
    
    sent_at = Column(DateTime, default=datetime.utcnow)
    opened_at = Column(DateTime, nullable=True)
    clicked_at = Column(DateTime, nullable=True)
    bounced = Column(Boolean, default=False)
    bounce_reason = Column(String(200), nullable=True)
    
    # Relationships
    edition = relationship("NewsletterEdition", back_populates="send_logs")
    
    def __repr__(self):
        return f"<NewsletterSendLog(edition={self.edition_id}, subscriber={self.subscriber_id})>"


class GDPRConsentLog(Base):
    """Audit log for GDPR consent tracking"""
    __tablename__ = "gdpr_consent_log"
    
    id = Column(Integer, primary_key=True, index=True)
    subscriber_id = Column(Integer, ForeignKey("newsletter_subscribers.id", ondelete="CASCADE"), index=True)
    action = Column(String(50), nullable=False)  # consent_given, consent_withdrawn, data_exported, data_deleted
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    privacy_version = Column(String(10), nullable=True)
    details = Column(JSON, nullable=True)  # Additional context
    
    def __repr__(self):
        return f"<GDPRConsentLog(action={self.action}, timestamp={self.timestamp})>"


class CustomNewsletterContent(Base):
    """
    Personalized newsletter content for paid subscribers.
    
    Stores:
    - Weekly category summaries from vector DB
    - Agent-generated custom articles
    - Knowledge graphs for interactive viewing
    """
    __tablename__ = "custom_newsletter_content"
    
    id = Column(Integer, primary_key=True, index=True)
    subscriber_id = Column(Integer, ForeignKey("newsletter_subscribers.id", ondelete="CASCADE"), index=True)
    edition_id = Column(Integer, ForeignKey("newsletter_editions.id", ondelete="SET NULL"), nullable=True)
    
    # Weekly category summaries (built from vector DB)
    # Format: {"Coding": {"articles": [...], "summary": "..."}, ...}
    category_summaries = Column(JSON, nullable=True)
    
    # Agent-generated custom article (from monthly request)
    agent_article_title = Column(String(300), nullable=True)
    agent_article_content = Column(Text, nullable=True)
    agent_article_summary = Column(Text, nullable=True)
    agent_article_knowledge_graph = Column(JSON, nullable=True)  # Interactive KG data
    agent_article_sources = Column(JSON, nullable=True)  # Source URLs and titles
    
    # Metadata
    generated_at = Column(DateTime, default=datetime.utcnow)
    content_type = Column(String(50), default="category_summary")  # category_summary, agent_request
    
    # PDF generation (Premium tier)
    pdf_path = Column(String(500), nullable=True)
    pdf_generated_at = Column(DateTime, nullable=True)
    
    # Delivery tracking
    included_in_newsletter = Column(Boolean, default=False)
    delivered_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<CustomNewsletterContent(subscriber={self.subscriber_id}, type={self.content_type})>"


class GrandmasterBacklog(Base):
    """
    Full transparency log of Grand Master agent activity.
    
    Captures every step, tool usage, and source for 100% verifiable agent behavior.
    Used for Premium tier transparency feature.
    """
    __tablename__ = "grandmaster_backlogs"
    
    id = Column(Integer, primary_key=True, index=True)
    subscriber_id = Column(Integer, ForeignKey("newsletter_subscribers.id", ondelete="CASCADE"), index=True)
    content_id = Column(Integer, ForeignKey("custom_newsletter_content.id", ondelete="SET NULL"), nullable=True)
    
    # Session identification
    session_id = Column(String(100), unique=True, index=True)
    
    # Timing
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    execution_time_seconds = Column(Integer, nullable=True)
    
    # Request context
    topic = Column(String(200), nullable=True)
    date_from = Column(DateTime, nullable=True)
    date_to = Column(DateTime, nullable=True)
    source_count_requested = Column(Integer, nullable=True)
    original_request = Column(Text, nullable=True)
    
    # Full transparency data
    # Each step: {"step": 1, "timestamp": "...", "action": "search", "tool": "arxiv", "result_preview": "..."}
    steps = Column(JSON, default=[])
    
    # Tools used: ["arxiv", "pubmed", "web_search", ...]
    tools_used = Column(JSON, default=[])
    
    # Sources consulted: [{"url": "...", "title": "...", "accessed_at": "..."}]
    sources_consulted = Column(JSON, default=[])
    
    # Final output reference
    final_article_title = Column(String(300), nullable=True)
    knowledge_graph = Column(JSON, nullable=True)
    
    # Metrics
    total_tokens_used = Column(Integer, nullable=True)
    total_api_calls = Column(Integer, nullable=True)
    status = Column(String(20), default="running")  # running, completed, failed
    error_message = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<GrandmasterBacklog(session={self.session_id}, status={self.status})>"


# Helper functions
def generate_secure_token() -> str:
    """Generate a secure random token for unsubscribe/verification links"""
    return secrets.token_urlsafe(48)


# Newsletter topics configuration (Free tiers)
NEWSLETTER_TOPICS = {
    "ai_tech": {
        "name": "Weekly AI Tech News",
        "name_hu": "Heti AI Tech Hírek",
        "description": "Latest AI models, APIs, frameworks, and developer tools",
        "schedule_day": "monday",
        "schedule_hour": 9,
        "schedule_minute": 0
    },
    "general_ai": {
        "name": "Weekly General AI News",
        "name_hu": "Heti Általános AI Hírek",
        "description": "AI in industry, business applications, and societal impact",
        "schedule_day": "wednesday",
        "schedule_hour": 9,
        "schedule_minute": 0
    },
    "ai_human": {
        "name": "Weekly AI & Human Relations",
        "name_hu": "Heti AI és Emberi Kapcsolatok",
        "description": "AI ethics, job market trends, and human-AI collaboration",
        "schedule_day": "friday",
        "schedule_hour": 9,
        "schedule_minute": 0
    }
}

# Subscription tier configuration
SUBSCRIPTION_TIERS = {
    "free": {
        "name": "Free",
        "name_hu": "Ingyenes",
        "price_monthly": 0,
        "features": [
            "3 weekly newsletters",
            "Basic AI news coverage"
        ],
        "agent_requests_per_month": 0,
        "has_knowledge_graph": False,
        "has_pdf_download": False,
        "has_backlog_access": False
    },
    "custom": {
        "name": "Custom Builder",
        "name_hu": "Egyedi Építő",
        "price_monthly": 499,  # €4.99 in cents
        "stripe_price_id": None,  # Set after Stripe setup
        "features": [
            "Select article categories",
            "Weekly category summaries from vector DB",
            "Interactive Knowledge Graph",
            "1 agent request per month"
        ],
        "agent_requests_per_month": 1,
        "has_knowledge_graph": True,
        "has_pdf_download": False,
        "has_backlog_access": False
    },
    "premium": {
        "name": "Grand Master Premium",
        "name_hu": "Grand Master Prémium",
        "price_monthly": 999,  # €9.99 in cents
        "stripe_price_id": None,  # Set after Stripe setup
        "features": [
            "All Custom Builder features",
            "Exclusive synthesizer content (longer, review-style)",
            "PDF download of all content",
            "Full agent backlog transparency",
            "5 agent requests per month"
        ],
        "agent_requests_per_month": 5,
        "has_knowledge_graph": True,
        "has_pdf_download": True,
        "has_backlog_access": True
    }
}

# Available categories for Custom/Premium tier selection
NEWSLETTER_CATEGORIES = [
    "Coding",
    "Science",
    "Medical AI",
    "Chemistry",
    "arXiv",
    "China AI",
    "Social Science",
    "Editorial"
]
