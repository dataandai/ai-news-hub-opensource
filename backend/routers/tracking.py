"""
Article Tracking Router
Handles read tracking, streak calculation, and saved articles
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta
from typing import Optional, List
from pydantic import BaseModel

from database import get_db
from models.user import User
from auth import get_current_user

router = APIRouter(prefix="/api/tracking", tags=["Tracking"])


class ArticleRead(BaseModel):
    article_id: int


class SavedArticle(BaseModel):
    id: int
    article_id: int
    title: str
    category: Optional[str]
    saved_at: datetime


class TrackingStats(BaseModel):
    articles_read_today: int
    streak_days: int
    saved_articles_count: int


def get_user_from_db(db: Session, current_user: dict) -> User:
    """Helper to get actual User object from database."""
    user_id = current_user.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User ID not found")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.post("/read")
async def track_article_read(
    data: ArticleRead,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Track when a user reads an article.
    Updates daily count and streak.
    """
    user = get_user_from_db(db, current_user)
    
    today = datetime.utcnow().date()
    user_last_read = user.last_read_date.date() if user.last_read_date else None
    
    # Check if this is a new day
    if user_last_read != today:
        # Reset daily counter for new day
        user.articles_read_today = 1
        
        # Update streak
        if user_last_read == today - timedelta(days=1):
            # Yesterday was read - increment streak
            user.streak_days = (user.streak_days or 0) + 1
        elif user_last_read != today:
            # Streak broken - reset to 1
            user.streak_days = 1
    else:
        # Same day - just increment counter
        user.articles_read_today = (user.articles_read_today or 0) + 1
    
    user.last_read_date = datetime.utcnow()
    
    # Record the read in tracking table
    db.execute(
        text("""
            INSERT INTO user_article_reads (user_id, article_id, read_at)
            VALUES (:user_id, :article_id, :read_at)
            ON CONFLICT DO NOTHING
        """),
        {"user_id": user.id, "article_id": data.article_id, "read_at": datetime.utcnow()}
    )
    
    db.commit()
    
    return {
        "success": True,
        "articles_read_today": user.articles_read_today,
        "streak_days": user.streak_days
    }


@router.post("/save/{article_id}")
async def save_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Save an article for later reading."""
    user = get_user_from_db(db, current_user)
    
    # Check if already saved
    existing = db.execute(
        text("SELECT id FROM user_saved_articles WHERE user_id = :user_id AND article_id = :article_id"),
        {"user_id": user.id, "article_id": article_id}
    ).fetchone()
    
    if existing:
        return {"success": True, "message": "Already saved", "saved_articles_count": user.saved_articles_count or 0}
    
    # Save the article
    db.execute(
        text("""
            INSERT INTO user_saved_articles (user_id, article_id, saved_at)
            VALUES (:user_id, :article_id, :saved_at)
        """),
        {"user_id": user.id, "article_id": article_id, "saved_at": datetime.utcnow()}
    )
    
    user.saved_articles_count = (user.saved_articles_count or 0) + 1
    db.commit()
    
    return {
        "success": True,
        "message": "Article saved",
        "saved_articles_count": user.saved_articles_count
    }


@router.delete("/save/{article_id}")
async def unsave_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Remove an article from saved list."""
    user = get_user_from_db(db, current_user)
    
    result = db.execute(
        text("DELETE FROM user_saved_articles WHERE user_id = :user_id AND article_id = :article_id"),
        {"user_id": user.id, "article_id": article_id}
    )
    
    if result.rowcount > 0:
        user.saved_articles_count = max(0, (user.saved_articles_count or 0) - 1)
        db.commit()
        return {"success": True, "message": "Article removed", "saved_articles_count": user.saved_articles_count}
    
    return {"success": False, "message": "Article was not saved"}


@router.get("/saved", response_model=List[SavedArticle])
async def get_saved_articles(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get user's saved articles with titles and links."""
    user = get_user_from_db(db, current_user)
    
    result = db.execute(
        text("""
            SELECT 
                sa.id,
                sa.article_id,
                a.title,
                a.category,
                sa.saved_at
            FROM user_saved_articles sa
            JOIN articles a ON sa.article_id = a.id
            WHERE sa.user_id = :user_id
            ORDER BY sa.saved_at DESC
            LIMIT 50
        """),
        {"user_id": user.id}
    ).fetchall()
    
    return [
        SavedArticle(
            id=row.id,
            article_id=row.article_id,
            title=row.title or "Untitled",
            category=row.category,
            saved_at=row.saved_at
        )
        for row in result
    ]


@router.get("/stats", response_model=TrackingStats)
async def get_tracking_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get user's current tracking statistics."""
    user = get_user_from_db(db, current_user)
    
    # Check if we need to reset daily counter (if last read was yesterday)
    today = datetime.utcnow().date()
    last_read = user.last_read_date.date() if user.last_read_date else None
    
    articles_today = user.articles_read_today or 0
    if last_read and last_read != today:
        articles_today = 0  # New day, not yet read
    
    return TrackingStats(
        articles_read_today=articles_today,
        streak_days=user.streak_days or 0,
        saved_articles_count=user.saved_articles_count or 0
    )
