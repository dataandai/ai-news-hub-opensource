"""
User Activity Models
Models for tracking user reading history, saved articles, and preferences.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from database import Base


class ReadingHistory(Base):
    """Track articles read by users."""
    __tablename__ = "reading_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False, index=True)
    read_at = Column(DateTime, server_default=func.now())
    read_duration_seconds = Column(Integer, default=0)


class SavedArticle(Base):
    """Articles saved by users for later reading."""
    __tablename__ = "saved_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False, index=True)
    saved_at = Column(DateTime, server_default=func.now())


class UserPreferences(Base):
    """User preferences for personalized content."""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    preferences = Column(JSON, default={})  # {"categories": ["science", "coding"], ...}
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
