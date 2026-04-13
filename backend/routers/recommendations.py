"""
Article Recommendations Router
Provides personalized article recommendations based on user reading history
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta
from typing import List, Optional
from pydantic import BaseModel

from database import get_db
from models.user import User
from auth import get_current_user

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


class RecommendedArticle(BaseModel):
    id: int
    title: str
    summary: str
    category: Optional[str]
    image_url: Optional[str]
    timestamp: Optional[str]
    reason: str  # Why this was recommended


@router.get("/for-you", response_model=List[RecommendedArticle])
async def get_recommendations(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get personalized article recommendations for the user.
    Uses reading history to find similar articles by category.
    """
    user_id = current_user.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User ID not found")
    
    # Get user's already read article IDs (to exclude)
    read_ids = db.execute(
        text("SELECT DISTINCT article_id FROM user_article_reads WHERE user_id = :user_id"),
        {"user_id": user_id}
    ).fetchall()
    read_article_ids = [row[0] for row in read_ids]
    
    # Get saved article IDs (to exclude)
    saved_ids = db.execute(
        text("SELECT DISTINCT article_id FROM user_saved_articles WHERE user_id = :user_id"),
        {"user_id": user_id}
    ).fetchall()
    saved_article_ids = [row[0] for row in saved_ids]
    
    exclude_ids = list(set(read_article_ids + saved_article_ids))
    
    # Get user's recently read categories
    categories = []
    if read_article_ids:
        read_categories = db.execute(
            text("""
                SELECT DISTINCT a.category 
                FROM articles a
                WHERE a.id = ANY(:article_ids)
                AND a.category IS NOT NULL
            """),
            {"article_ids": read_article_ids}
        ).fetchall()
        categories = [row[0] for row in read_categories if row[0]]
    
    # If no reading history, use popular categories
    if not categories:
        categories = ["AI Technology", "Medical AI", "Science", "Business"]
    
    # Build recommendation list
    recommendations = []
    
    for category in categories[:3]:  # Top 3 categories
        # Build query with exclude IDs
        if exclude_ids:
            query = text("""
                SELECT id, title, summary, category, image_url, timestamp
                FROM articles
                WHERE category = :category
                AND id != ALL(:exclude_ids)
                ORDER BY timestamp DESC
                LIMIT 2
            """)
            params = {"category": category, "exclude_ids": exclude_ids}
        else:
            query = text("""
                SELECT id, title, summary, category, image_url, timestamp
                FROM articles
                WHERE category = :category
                ORDER BY timestamp DESC
                LIMIT 2
            """)
            params = {"category": category}
        
        articles = db.execute(query, params).fetchall()
        
        for article in articles:
            if len(recommendations) >= limit:
                break
            recommendations.append(RecommendedArticle(
                id=article.id,
                title=article.title,
                summary=article.summary[:200] + "..." if article.summary and len(article.summary) > 200 else article.summary or "",
                category=article.category,
                image_url=article.image_url,
                timestamp=article.timestamp.isoformat() if article.timestamp else None,
                reason=f"Based on your interest in {category}"
            ))
            exclude_ids.append(article.id)
    
    # Fill with latest articles if not enough recommendations
    if len(recommendations) < limit:
        if exclude_ids:
            query = text("""
                SELECT id, title, summary, category, image_url, timestamp
                FROM articles
                WHERE id != ALL(:exclude_ids)
                ORDER BY timestamp DESC
                LIMIT :limit
            """)
            params = {"exclude_ids": exclude_ids, "limit": limit - len(recommendations)}
        else:
            query = text("""
                SELECT id, title, summary, category, image_url, timestamp
                FROM articles
                ORDER BY timestamp DESC
                LIMIT :limit
            """)
            params = {"limit": limit - len(recommendations)}
        
        latest = db.execute(query, params).fetchall()
        
        for article in latest:
            recommendations.append(RecommendedArticle(
                id=article.id,
                title=article.title,
                summary=article.summary[:200] + "..." if article.summary and len(article.summary) > 200 else article.summary or "",
                category=article.category,
                image_url=article.image_url,
                timestamp=article.timestamp.isoformat() if article.timestamp else None,
                reason="Trending now"
            ))
    
    return recommendations[:limit]
