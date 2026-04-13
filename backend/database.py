from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://ainews_user:ainews_password@ai-news-db:5432/ainews"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    summary = Column(Text)
    category = Column(String, index=True)
    source = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    expert_count = Column(Integer, default=1)
    featured = Column(Integer, default=0)  # 0 or 1 for boolean
    agent_result = Column(Text)  # Store full agent output
    image_url = Column(String, nullable=True)
    helpful_count = Column(Integer, default=0)  # Thumbs up count
    views = Column(Integer, default=0)  # Article view count
    comments_count = Column(Integer, default=0)  # Total comments for this article
    knowledge_graph = Column(Text, nullable=True)  # JSON string of knowledge graph


class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, index=True)  # Foreign key to Article
    author_name = Column(String)
    author_email = Column(String)  # Not displayed, for moderation only
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)  # Track edits
    is_edited = Column(Integer, default=0)  # 0 = not edited, 1 = edited
    status = Column(String, default="pending")  # pending, approved, rejected
    moderation_reason = Column(Text)  # AI moderation feedback

class ArticleLike(Base):
    __tablename__ = "article_likes"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, index=True)  # Foreign key to Article
    user_identifier = Column(String, index=True)  # IP hash or session ID
    created_at = Column(DateTime, default=datetime.utcnow)

class ArticleArchive(Base):
    __tablename__ = "article_archive"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, index=True)  # Reference to Article
    timestamp = Column(DateTime, index=True)
    title = Column(String, index=True)
    author = Column(String)  # Agent name
    lead = Column(Text)  # First paragraph or summary excerpt
    keywords = Column(Text)  # Comma-separated keywords
    references = Column(Text)  # Source URLs
    text_content = Column(Text)  # Full article content
    category = Column(String, index=True)
    embedding_id = Column(String)  # Qdrant vector ID (for vector search)

class NewsletterSubscriber(Base):
    """
    Newsletter subscriber with GDPR compliance and payment tiers.
    
    Features:
    - Topic preferences (ai_tech, general_ai, ai_human)
    - GDPR consent tracking with timestamp and IP
    - Email verification (double opt-in)
    - Secure one-click unsubscribe tokens
    - Subscription tiers (free, custom, premium)
    - Custom category selections
    - Monthly agent request capability
    """
    __tablename__ = "newsletter_subscribers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    
    # Link to User account (for logged-in subscribers)
    user_id = Column(Integer, nullable=True, index=True)  # References users.id
    
    # GDPR Consent Tracking
    gdpr_consent = Column(Integer, default=0)  # 1 = consented, 0 = not consented
    gdpr_consent_date = Column(DateTime, nullable=True)
    gdpr_consent_ip = Column(String(45), nullable=True)  # IPv4/IPv6
    privacy_version = Column(String(10), default="1.0")  # Track policy version
    
    # Topic Preferences (JSON array of topic IDs)
    # Options: "ai_tech", "general_ai", "ai_human"
    topic_preferences = Column(Text, default='["ai_tech", "general_ai", "ai_human"]')
    
    # Subscription Status
    subscribed_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Integer, default=1)  # 1 = subscribed, 0 = unsubscribed
    unsubscribed_at = Column(DateTime, nullable=True)
    
    # Email Verification (Double Opt-In)
    email_verified = Column(Integer, default=0)  # 1 = verified, 0 = not verified
    verification_token = Column(String(64), nullable=True, unique=True)
    verification_sent_at = Column(DateTime, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    
    # One-Click Unsubscribe (RFC 8058)
    unsubscribe_token = Column(String(64), unique=True, nullable=True)
    
    # Tracking
    last_email_sent_at = Column(DateTime, nullable=True)
    total_emails_received = Column(Integer, default=0)
    
    # ============== PAYMENT TIER FIELDS ==============
    
    # Subscription tier: free, custom (€4.99), premium (€9.99)
    subscription_tier = Column(String(20), default='free', index=True)
    
    # Stripe integration
    stripe_customer_id = Column(String(100), nullable=True, index=True)
    stripe_subscription_id = Column(String(100), nullable=True)
    subscription_status = Column(String(20), default='none')  # none, active, canceled, past_due
    subscription_started_at = Column(DateTime, nullable=True)
    subscription_ends_at = Column(DateTime, nullable=True)
    
    # Custom tier: Category selections (for weekly summaries)
    # JSON array: ["Coding", "Science", "Medical AI", ...]
    custom_categories = Column(Text, default='[]')
    
    # Monthly Agent Request (1/month for custom and premium)
    agent_request_topic = Column(Text, nullable=True)
    agent_request_date_from = Column(DateTime, nullable=True)
    agent_request_date_to = Column(DateTime, nullable=True)
    agent_request_source_count = Column(Integer, default=3)  # 1-3, 3-5, 5+
    agent_request_description = Column(Text, nullable=True)
    agent_request_submitted_at = Column(DateTime, nullable=True)
    agent_request_status = Column(String(20), nullable=True)  # pending, processing, completed, failed
    agent_request_reset_at = Column(DateTime, nullable=True)  # Reset monthly
    
    def __repr__(self):
        return f"<NewsletterSubscriber(email={self.email}, tier={self.subscription_tier}, active={self.is_active})>"

class ArticleTranslation(Base):
    __tablename__ = "article_translations"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, index=True, nullable=False)  # Foreign key to Article
    language_code = Column(String(5), index=True, nullable=False)  # ISO 639-1 code
    translated_title = Column(Text, nullable=False)
    translated_summary = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    """Initialize database tables"""
    # Import models to ensure they are registered with Base.metadata
    try:
        from models.user import User
        from models.auth_audit import AuthAuditLog
        from models.session import UserSession
        print("✅ Registered Auth models for creation")
    except ImportError as e:
        print(f"⚠️ Could not import Auth models: {e}")
    
    # Import subscription models
    try:
        from models.subscription_models import (
            SubscriptionPlan, Subscription, UserArticle, Invoice
        )
        print("✅ Registered Subscription models for creation")
    except ImportError as e:
        print(f"⚠️ Could not import Subscription models: {e}")

    # Import newsletter models
    try:
        from models.newsletter import (
            NewsletterEdition, NewsletterSendLog, GDPRConsentLog,
            CustomNewsletterContent, GrandmasterBacklog
        )
        print("✅ Registered Newsletter models for creation")
    except ImportError as e:
        print(f"⚠️ Could not import Newsletter models: {e}")

    Base.metadata.create_all(bind=engine)
    
    Base.metadata.create_all(bind=engine)
    
    # Seed default admin user (DEVELOPMENT ONLY)
    # SECURITY: Default admin is only created in development environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    if ENVIRONMENT == "production":
        print("🔒 Production mode: Skipping default admin user seeding")
        print("   To create an admin user, use the CLI or API with a strong password")
    else:
        try:
            from models.user import User
            from auth import hash_password
            
            db = SessionLocal()
            try:
                admin = db.query(User).filter(User.username == "admin").first()
                if not admin:
                    print("👤 Creating default admin user (DEV ONLY)...")
                    print("⚠️ WARNING: Change this password before deploying to production!")
                    new_admin = User(
                        username="admin",
                        email="admin@ainewsportal.com",
                        password_hash=hash_password("admin123"),
                        role="admin",
                        is_active=True
                    )
                    db.add(new_admin)
                    db.commit()
                    print("✅ Default admin user created (password: admin123)")
                else:
                    print("👤 Admin user already exists")
            except Exception as e:
                print(f"⚠️ Error seeding admin user: {e}")
            finally:
                db.close()
        except Exception as e:
            print(f"⚠️ Could not seed database: {e}")

    # Check if knowledge_graph column exists, if not add it
    from sqlalchemy import text
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE articles ADD COLUMN knowledge_graph TEXT"))
            conn.commit()
            print("✅ Added knowledge_graph column to articles table")
        except Exception as e:
            # Column likely exists
            pass
        

        
        # Create auth tables if they don't exist
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(20) DEFAULT 'user',
                    is_active BOOLEAN DEFAULT TRUE,
                    two_factor_enabled BOOLEAN DEFAULT FALSE,
                    two_factor_secret VARCHAR(255),
                    recovery_codes JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    failed_login_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP,
                    password_changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.commit()
            print("✅ Created users table")
        except Exception as e:
            pass
        
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    refresh_token_hash VARCHAR(64) NOT NULL,
                    ip_address VARCHAR(45),
                    user_agent VARCHAR(500),
                    device_name VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    last_used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    revoked BOOLEAN DEFAULT FALSE,
                    revoked_at TIMESTAMP,
                    revoked_reason VARCHAR(100)
                )
            """))
            conn.commit()
            print("✅ Created user_sessions table")
        except Exception as e:
            pass
        
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS auth_audit_log (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
                    username VARCHAR(50),
                    action VARCHAR(50) NOT NULL,
                    success BOOLEAN DEFAULT TRUE,
                    details JSONB,
                    ip_address VARCHAR(45),
                    user_agent VARCHAR(500),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.commit()
            print("✅ Created auth_audit_log table")
        except Exception as e:
            pass

def get_db():
    """Dependency for getting DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
