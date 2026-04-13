"""
User model for authentication with 2FA support
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class User(Base):
    """
    User account model with 2FA support.
    
    Supports:
    - Password hashing (bcrypt)
    - TOTP-based 2FA
    - Recovery codes
    - Account lockout
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)  # bcrypt hash
    role = Column(String(20), default="user", index=True)  # admin, user
    is_active = Column(Boolean, default=True)
    
    # 2FA Fields
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(255), nullable=True)  # Encrypted TOTP secret
    recovery_codes = Column(JSON, nullable=True)  # Encrypted, hashed recovery codes
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Security
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)  # Account lockout
    password_changed_at = Column(DateTime, default=datetime.utcnow)
    
    # Article Tracking Fields
    articles_read_today = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    saved_articles_count = Column(Integer, default=0)
    last_read_date = Column(DateTime, nullable=True)  # Last date user read an article
    
    # Relationships
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(username={self.username}, role={self.role})>"
    
    def is_locked(self) -> bool:
        """Check if account is locked"""
        if self.locked_until is None:
            return False
        return datetime.utcnow() < self.locked_until
    
    def increment_failed_attempts(self, max_attempts: int = 5, lockout_minutes: int = 30):
        """Increment failed login count and lock if threshold reached"""
        from datetime import timedelta
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= max_attempts:
            self.locked_until = datetime.utcnow() + timedelta(minutes=lockout_minutes)
    
    def reset_failed_attempts(self):
        """Reset failed login counter on successful login"""
        self.failed_login_attempts = 0
        self.locked_until = None
        self.last_login = datetime.utcnow()
