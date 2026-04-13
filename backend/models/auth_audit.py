"""
Authentication audit log for security monitoring
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from datetime import datetime

from database import Base


class AuthAuditLog(Base):
    """
    Logs all authentication-related events for security monitoring.
    
    Tracked events:
    - login_success, login_failed
    - logout
    - 2fa_setup, 2fa_enabled, 2fa_disabled, 2fa_verified, 2fa_failed
    - password_change
    - recovery_code_used
    - session_revoked
    - account_locked, account_unlocked
    """
    __tablename__ = "auth_audit_log"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    username = Column(String(50), nullable=True)  # Store username even if user is deleted
    
    # Event info
    action = Column(String(50), nullable=False, index=True)
    success = Column(Boolean, default=True)
    details = Column(JSON, nullable=True)  # Additional context
    
    # Request metadata
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    
    # Timestamp
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<AuthAuditLog(action={self.action}, user_id={self.user_id}, success={self.success})>"


def log_auth_event(
    db,
    action: str,
    success: bool = True,
    user_id: int = None,
    username: str = None,
    ip_address: str = None,
    user_agent: str = None,
    details: dict = None
):
    """
    Helper function to create audit log entries.
    
    Usage:
        log_auth_event(db, "login_success", user_id=1, ip_address="1.2.3.4")
    """
    log = AuthAuditLog(
        user_id=user_id,
        username=username,
        action=action,
        success=success,
        ip_address=ip_address,
        user_agent=user_agent,
        details=details
    )
    db.add(log)
    db.commit()
    return log
