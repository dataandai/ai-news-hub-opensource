from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from pydantic import BaseModel

from database import get_db, Article
from models.user_activity import ReadingHistory, SavedArticle, UserPreferences
from auth import get_current_user
import random

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

# Pydantic Schemas
class UserDashboardStats(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_superuser: bool
    role: str
    subscription_tier: Optional[str]
    articles_read_today: int
    articles_read_month: int
    saved_articles_count: int
    streak_days: int

class ArticlePreview(BaseModel):
    id: int
    title: str
    summary: str
    category: str
    timestamp: datetime
    image_url: Optional[str] = None
    
# Endpoints

@router.get("/me", response_model=UserDashboardStats)
async def get_dashboard_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get current user's personalized dashboard stats.
    """
    # 1. Calc stats
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = today.replace(day=1)
    
    user_id = current_user.get("user_id")
    
    read_today = db.query(ReadingHistory).filter(
        ReadingHistory.user_id == user_id,
        ReadingHistory.read_at >= today
    ).count()
    
    read_month = db.query(ReadingHistory).filter(
        ReadingHistory.user_id == user_id,
        ReadingHistory.read_at >= month_start
    ).count()
    
    saved_count = db.query(SavedArticle).filter(
        SavedArticle.user_id == user_id
    ).count()
    
    # Mock streak calculation based on activity dates (simplified)
    # real impl would query distinct days of ReadingHistory
    streak = 1 if read_today > 0 else 0 
    
    # Return User + Stats
    email = current_user.get("email", "")
    return {
        "id": user_id,
        "email": email,
        "full_name": email.split("@")[0] if email else "User", 
        "is_superuser": current_user.get("role", "user") == "admin",
        "role": current_user.get("role", "user"),
        "subscription_tier": "free",
        "articles_read_today": read_today,
        "articles_read_month": read_month,
        "saved_articles_count": saved_count,
        "streak_days": streak
    }

@router.get("/for-you", response_model=List[ArticlePreview])
async def get_dashboard_feed(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get personalized feed for the user.
    Logic:
    1. Check UserPreferences for categories.
    2. Check ReadingHistory for top categories.
    3. Return mix of matching categories + latest news.
    """
    # 1. Get preferences
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.get("user_id")).first()
    preferred_categories = []
    if prefs and prefs.preferences:
        preferred_categories = prefs.preferences.get("categories", [])
        
    # 2. Query articles
    query = db.query(Article)
    
    if preferred_categories:
        # Filter by preferences if any
        query = query.filter(Article.category.in_(preferred_categories))
    
    # Just get latest 10 for now as MVP
    articles = query.order_by(Article.timestamp.desc()).limit(10).all()
    
    # Fallback if no specific prefs or not enough articles
    if len(articles) < 5:
        more_articles = db.query(Article).order_by(Article.timestamp.desc()).limit(10).all()
        # manual merge/dedupe if needed, but for MVP just returning what we have
        articles = more_articles

    return [
        ArticlePreview(
            id=a.id,
            title=a.title,
            summary=a.summary,
            category=a.category,
            timestamp=a.timestamp,
            image_url=a.image_url
        ) for a in articles
    ]

@router.post("/read/{article_id}")
async def track_article_read(article_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Record that a user read an article.
    """
    # Check if article exists
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
        
    # Create record
    history = ReadingHistory(
        user_id=current_user.get("user_id"),
        article_id=article_id,
        read_duration_seconds=60 # Mock duration for now, client could send actual time
    )
    db.add(history)
    db.commit()
    return {"status": "recorded"}

@router.post("/save/{article_id}")
async def save_article(article_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Save an article for later.
    """
    # Check if article exists
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
        
    # Check if already saved
    existing = db.query(SavedArticle).filter(
        SavedArticle.user_id == current_user.get("user_id"),
        SavedArticle.article_id == article_id
    ).first()
    
    if existing:
        return {"status": "already_saved", "message": "Article already saved"}
        
    saved = SavedArticle(
        user_id=current_user.get("user_id"),
        article_id=article_id
    )
    db.add(saved)
    db.commit()
    return {"status": "saved"}

@router.delete("/save/{article_id}")
async def unsave_article(article_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Remove article from saved list.
    """
    saved = db.query(SavedArticle).filter(
        SavedArticle.user_id == current_user.get("user_id"),
        SavedArticle.article_id == article_id
    ).first()
    
    if not saved:
        raise HTTPException(status_code=404, detail="Article not found in saved list")
        
    db.delete(saved)
    db.commit()
    return {"status": "removed"}
