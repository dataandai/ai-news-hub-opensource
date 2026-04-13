"""
User session model for token management and session tracking
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from database import Base


class UserSession(Base):
    """
    Tracks active user sessions for token revocation and session management.
    
    Each refresh token creates a new session record.
    Sessions can be revoked individually or all at once (e.g., on password change).
    """
    __tablename__ = "user_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Token tracking (store hash, not actual token)
    refresh_token_hash = Column(String(64), nullable=False, index=True)  # SHA256 hash
    
    # Session metadata
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    device_name = Column(String(100), nullable=True)  # Parsed from user agent
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    last_used_at = Column(DateTime, default=datetime.utcnow)
    
    # Status
    revoked = Column(Boolean, default=False)
    revoked_at = Column(DateTime, nullable=True)
    revoked_reason = Column(String(100), nullable=True)  # logout, password_change, admin_action
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<UserSession(id={self.id}, user_id={self.user_id}, revoked={self.revoked})>"
    
    def is_valid(self) -> bool:
        """Check if session is still valid"""
        if self.revoked:
            return False
        return datetime.utcnow() < self.expires_at
    
    def revoke(self, reason: str = "manual"):
        """Revoke this session"""
        self.revoked = True
        self.revoked_at = datetime.utcnow()
        self.revoked_reason = reason
