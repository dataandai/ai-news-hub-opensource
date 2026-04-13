"""
Articles Router

Handles article CRUD, search, RSS feed, helpful/unhelpful votes, and featured articles.
"""

from fastapi import APIRouter, Depends, Query, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from database import get_db, Article, ArticleLike
from typing import List, Optional
from datetime import datetime, timedelta
import hashlib
import random

router = APIRouter()


@router.get("/articles", tags=["Articles"])
async def get_articles(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get paginated list of articles"""
    query = db.query(Article)
    
    if category:
        query = query.filter(Article.category == category)
    
    articles = query.order_by(Article.timestamp.desc()).offset(offset).limit(limit).all()
    return articles


@router.get("/articles/{article_id}", tags=["Articles"])
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get single article by ID"""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/articles/{article_id}/pdf", tags=["Articles", "Export"])
@router.get("/api/articles/{article_id}/pdf", tags=["Articles", "Export"])
async def export_article_pdf(article_id: int, db: Session = Depends(get_db)):
    """
    Export article as PDF document.
    
    The PDF includes:
    - Article title and content (English original only)
    - Watermark indicating AI-generated content
    - Agent attribution (which AI agent created the article)
    - References section with source URLs
    - System information and timestamp
    """
    from fastapi.responses import StreamingResponse
    
    # Get article
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    try:
        from pdf_generator import create_article_pdf, extract_references_from_content
        
        # Determine agent name from category or source
        agent_mapping = {
            "AI & Technology": "Technology Analyst",
            "AI Technology": "Technology Analyst", 
            "Science": "Science Correspondent",
            "Medical": "Medical AI",
            "Business": "Business Analyst",
            "China": "China Correspondent",
            "North America": "North America Correspondent",
            "Europe": "Europe Correspondent",
            "Editor": "Editorial",
        }
        agent_name = agent_mapping.get(article.category, "Scout")
        
        # Extract references from content
        references = extract_references_from_content(article.summary or "")
        
        # Format timestamp
        timestamp_str = ""
        if article.timestamp:
            timestamp_str = article.timestamp.strftime("%Y-%m-%d %H:%M UTC")
        
        # Generate PDF
        pdf_buffer = create_article_pdf(
            article_title=article.title or "Untitled Article",
            article_content=article.summary or "",
            agent_name=agent_name,
            category=article.category or "General",
            source=article.source or "AI News Portal",
            references=references,
            timestamp=timestamp_str,
            article_id=article.id
        )
        
        # Create safe filename
        safe_title = "".join(c for c in (article.title or "article")[:50] if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')
        filename = f"AI_News_{article.id}_{safe_title}.pdf"
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=\"{filename}\"",
                "X-AI-Generated": "true",
                "X-Agent-Name": agent_name
            }
        )
        
    except ImportError as e:
        raise HTTPException(
            status_code=500, 
            detail=f"PDF generation module not available: {str(e)}. Please install reportlab: pip install reportlab"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate PDF: {str(e)}"
        )


@router.get("/api/articles/latest", tags=["Articles"])
async def get_latest_articles(limit: int = 20, db: Session = Depends(get_db)):
    """Get latest N articles"""
    articles = db.query(Article).order_by(Article.timestamp.desc()).limit(limit).all()
    return articles


@router.get("/api/articles/featured", tags=["Articles"])
async def get_featured_articles(db: Session = Depends(get_db)):
    """Get featured articles"""
    articles = db.query(Article).filter(Article.featured == 1).order_by(Article.timestamp.desc()).limit(5).all()
    return articles


@router.get("/api/articles/category/{category}", tags=["Articles"])
async def get_articles_by_category(category: str, limit: int = 20, db: Session = Depends(get_db)):
    """Get articles by category"""
    articles = db.query(Article).filter(Article.category == category).order_by(Article.timestamp.desc()).limit(limit).all()
    return articles


@router.get("/search", tags=["Articles"])
async def search_articles(
    q: str = Query(..., min_length=2),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search articles by title or summary"""
    search_pattern = f"%{q}%"
    articles = db.query(Article).filter(
        or_(
            Article.title.ilike(search_pattern),
            Article.summary.ilike(search_pattern)
        )
    ).order_by(Article.timestamp.desc()).limit(limit).all()
    
    return {"results": articles, "query": q, "count": len(articles)}


@router.get("/archive", tags=["Articles"])
async def get_archive(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get archived articles with pagination"""
    total = db.query(func.count(Article.id)).scalar()
    articles = db.query(Article).order_by(Article.timestamp.desc()).offset(skip).limit(limit).all()
    
    return {
        "articles": articles,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/rss", tags=["Articles"])
async def get_rss_feed(db: Session = Depends(get_db)):
    """Generate RSS feed for articles"""
    from fastapi.responses import Response
    
    articles = db.query(Article).order_by(Article.timestamp.desc()).limit(50).all()
    
    try:
        from rss_generator import generate_rss_feed
        rss_content = generate_rss_feed(articles)
    except ImportError:
        # Fallback minimal RSS
        rss_content = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
    <channel>
        <title>AI News Portal</title>
        <link>http://localhost:3000</link>
        <description>Latest AI News</description>
    </channel>
</rss>"""
    
    return Response(content=rss_content, media_type="application/xml")


@router.post("/articles/{article_id}/like", tags=["Articles"])
async def like_article(article_id: int, request: Request, db: Session = Depends(get_db)):
    """Thumbs up / helpful vote for an article"""
    # Get user identifier (IP address hashed for privacy)
    user_ip = request.client.host
    user_identifier = hashlib.sha256(user_ip.encode()).hexdigest()[:16]
    
    # Check if article exists
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Check if user already liked this article
    existing_like = db.query(ArticleLike).filter(
        ArticleLike.article_id == article_id,
        ArticleLike.user_identifier == user_identifier
    ).first()
    
    if existing_like:
        return {"status": "already_liked", "helpful_count": article.helpful_count}
    
    # Create new like
    new_like = ArticleLike(
        article_id=article_id,
        user_identifier=user_identifier
    )
    db.add(new_like)
    
    # Increment helpful count
    article.helpful_count += 1
    db.commit()
    db.refresh(article)
    
    return {"status": "liked", "helpful_count": article.helpful_count}


@router.post("/articles/{article_id}/unlike", tags=["Articles"])
async def unlike_article(article_id: int, request: Request, db: Session = Depends(get_db)):
    """Unlike an article (toggle off)"""
    user_ip = request.client.host
    user_identifier = hashlib.sha256(user_ip.encode()).hexdigest()[:16]
    
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Find and remove the like
    like = db.query(ArticleLike).filter(
        ArticleLike.article_id == article_id,
        ArticleLike.user_identifier == user_identifier
    ).first()
    
    if like:
        db.delete(like)
        article.helpful_count = max(0, article.helpful_count - 1)
        db.commit()
        db.refresh(article)
        return {"status": "unliked", "helpful_count": article.helpful_count}
    
    return {"status": "not_liked", "helpful_count": article.helpful_count}


@router.get("/api/trending", tags=["Articles"])
async def get_trending_topics(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    """Get trending topics based on recent article analysis"""
    from collections import Counter
    import re
    
    # Get articles from last 24 hours
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_articles = db.query(Article).filter(
        Article.timestamp >= yesterday
    ).all()
    
    # Extract hashtags/topics from titles and summaries
    topic_counts = Counter()
    
    for article in recent_articles:
        text = f"{article.title} {article.summary}"
        
        # Find hashtags
        hashtags = re.findall(r'#(\w+)', text)
        topic_counts.update(hashtag.lower() for hashtag in hashtags)
        
        # Find key tech terms
        tech_terms = ['ai', 'llm', 'gpt', 'claude', 'gemini', 'regulation', 
                     'quantum', 'opensource', 'ml', 'neural', 'transformer']
        for term in tech_terms:
            if term in text.lower():
                topic_counts[term] += 1
    
    # Get top N topics
    trending = []
    for topic, count in topic_counts.most_common(limit):
        growth = random.randint(-10, 50)  # Placeholder
        
        trending.append({
            "tag": topic,
            "mentions": count,
            "change": growth
        })
    
    return {
        "topics": trending,
        "timestamp": datetime.utcnow().isoformat()
    }
