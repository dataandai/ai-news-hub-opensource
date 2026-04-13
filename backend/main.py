from fastapi import FastAPI, BackgroundTasks, Depends, WebSocket, WebSocketDisconnect, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from typing import List
import uvicorn
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
import random
import json
import re
import time

# Load environment variables
load_dotenv()

# Import database
from database import init_db, get_db, Article, Comment, ArticleArchive, NewsletterSubscriber
from article_quality_control import validate_article_quality
from structured_logging import setup_logging, log_agent_action, log_article_event, log_api_request
from agents.news_crew import NewsCrew
from agents.medical_ai_crew import MedicalAICrew
from agents.arxiv_crew import ArxivCrew
from agents.editor_crew import EditorCrew
from agents.coding_crew import CodingCrew
from agents.science_crew import ScienceCrew
from agents.chemistry_crew import ChemistryCrew
from agents.china_ai_crew import ChinaAICrew
from agents.north_america_research_crew import NorthAmericaResearchCrew
from agents.event_assistant_crew import EventAssistantCrew
from agents.social_science_crew import SocialScienceCrew
from agents.editorial_synthesizer_crew import EditorialSynthesizerCrew
from kg_generator import generate_knowledge_graph
from backlog_manager import get_backlog_for_topic


# Import routers
from routers import health, newsletter, comments, websocket, articles, admin, agents, control, gdpr, subscriptions, billing, dashboard, newsletter_subscription, tracking, recommendations

# Setup structured JSON logging
import logging
logger = setup_logging(os.getenv("LOG_LEVEL", "INFO"))
logger.info("AI News Portal Backend initializing...")

# Import additional modules
try:
    from moderation import moderate_comment
except ImportError:
    def moderate_comment(content, author):
        return {"approved": True, "reason": "Auto-approved (moderation disabled)"}

try:
    from rss_generator import generate_rss_feed
except ImportError:
    def generate_rss_feed(articles):
        return "<?xml version='1.0'?><rss version='2.0'><channel></channel></rss>"

try:
    from vector_db import get_vector_db
except ImportError:
    def get_vector_db():
        return None

from websocket_manager import manager as ws_manager
from scheduler_manager import scheduler_manager

# Import security modules (with graceful fallback)
try:
    from security_middleware import setup_security_middleware
    from rate_limiting import setup_rate_limiting
    from auth import setup_auth_routes, get_current_admin
    from health import setup_health_routes
    SECURITY_ENABLED = True
except ImportError as e:
    print(f"⚠️ Security modules not available: {e}")
    SECURITY_ENABLED = False
    # Fallback for when auth is not available - deny all admin access
    async def get_current_admin():
        raise HTTPException(status_code=401, detail="Auth module not available")

try:
    from prometheus_fastapi_instrumentator import Instrumentator
    MONITORING_ENABLED = True
except ImportError:
    MONITORING_ENABLED = False

# Token limiting (if needed)
MAX_TOKENS = 1000000
def check_token_limit():
    """Check if within token limit"""
    try:
        with open("token_usage.json", "r") as f:
            data = json.load(f)
            usage = data.get("total_tokens", 0)
            return usage < MAX_TOKENS, usage
    except:
        return True, 0

def update_token_usage(tokens: int):
    """Update token usage"""
    try:
        try:
            with open("token_usage.json", "r") as f:
                data = json.load(f)
        except:
            data = {"total_tokens": 0}
        
        data["total_tokens"] = data.get("total_tokens", 0) + tokens
        
        with open("token_usage.json", "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"Error updating token usage: {e}")

# Pydantic models
class NewsRequest(BaseModel):
    topic: str
    category: str = "general"

class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    summary: str
    category: str
    source: str
    timestamp: str
    expert_count: int
    featured: bool
    image_url: str | None = None
    knowledge_graph: str | None = None

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Backend starting", extra={"component": "startup"})
    init_db()
    logger.info("Database initialized", extra={"component": "db"})
    
    # Start Scheduler
    scheduler = BackgroundScheduler()
    scheduler_manager.set_scheduler(scheduler)
    
    # 1. Run Editor Agent IMMEDIATELY (Background Task)
    # We use a separate thread or background task wrapper because lifespan is async
    # but we want this to happen right now to generate topics.
    # However, for safety, we'll schedule it to run in 10 seconds.
    print("📰 Scheduling Editor Agent to run immediately...")
    scheduler.add_job(run_editor_assignment, 'date', run_date=datetime.now() + timedelta(seconds=10), id='editor_startup')

    # 2. Schedule other agents with STAGGERED DELAYS (to wait for Editor's topics + prevent Rate Limits)
    # Editor runs at T+0
    # Science: T+10m
    # Chemistry: T+15m
    # Coding: T+20m
    # Arxiv: T+25m
    # Medical: T+30m
    # Social Science: T+35m
    
    base_delay = 10 # minutes
    stagger_step = 5 # minutes
    
    # Science Agent: Every 12 hours (Starts at T+10m)
    scheduler.add_job(run_science_agent, 'interval', hours=12, start_date=datetime.now()+timedelta(minutes=base_delay), id='science_agent')
    
    # Chemistry Agent: Every 12 hours (Starts at T+15m)
    scheduler.add_job(run_chemistry_agent, 'interval', hours=12, start_date=datetime.now()+timedelta(minutes=base_delay + stagger_step), id='chemistry_agent')
    
    # Coding Agent: Every 6 hours (Starts at T+20m)
    scheduler.add_job(run_coding_agent, 'interval', hours=6, start_date=datetime.now()+timedelta(minutes=base_delay + (stagger_step*2)), id='coding_agent')
    
    # Arxiv Agent: Every 6 hours (Starts at T+25m)
    scheduler.add_job(run_arxiv_agent, 'interval', hours=6, start_date=datetime.now()+timedelta(minutes=base_delay + (stagger_step*3)), id='arxiv_agent')
    
    # Medical AI Agent: Every 12 hours (Starts at T+30m)
    scheduler.add_job(run_medical_ai_agent, 'interval', hours=12, start_date=datetime.now()+timedelta(minutes=base_delay + (stagger_step*4)), id='medical_ai_agent')
    
    # Social Science Agent: Every 12 hours (Starts at T+35m)
    scheduler.add_job(run_social_science_agent, 'interval', hours=12, start_date=datetime.now()+timedelta(minutes=base_delay + (stagger_step*5)), id='social_science_agent')
    
    # China AI Agent: Every 8 hours (Starts at T+40m)
    scheduler.add_job(run_china_ai_agent, 'interval', hours=8, start_date=datetime.now()+timedelta(minutes=base_delay + (stagger_step*6)), id='china_ai_agent')
    
    # Editorial Agent: Every Friday at 17:00 (Weekly Editorial)
    scheduler.add_job(run_editorial_agent, 'cron', day_of_week='fri', hour=17, minute=0, id='editorial_weekly')
    
    # Event Assistant: Every day at 08:00
    scheduler.add_job(run_event_assistant, 'cron', hour=8, minute=0, id='event_assistant_daily')
    
    # ═══════════════════════════════════════════════════════════════
    # NEWSLETTER SCHEDULER - Weekly automated newsletter sends
    # ═══════════════════════════════════════════════════════════════
    try:
        from agents.newsletter_crew import send_scheduled_newsletter
        
        # Weekly AI Tech News: Monday 09:00 UTC
        scheduler.add_job(
            send_scheduled_newsletter, 
            'cron', 
            day_of_week='mon', 
            hour=9, 
            minute=0, 
            id='newsletter_ai_tech',
            kwargs={'topic': 'ai_tech'}
        )
        
        # Weekly General AI News: Wednesday 09:00 UTC
        scheduler.add_job(
            send_scheduled_newsletter, 
            'cron', 
            day_of_week='wed', 
            hour=9, 
            minute=0, 
            id='newsletter_general_ai',
            kwargs={'topic': 'general_ai'}
        )
        
        # Weekly AI & Human Relations: Friday 09:00 UTC
        scheduler.add_job(
            send_scheduled_newsletter, 
            'cron', 
            day_of_week='fri', 
            hour=9, 
            minute=0, 
            id='newsletter_ai_human',
            kwargs={'topic': 'ai_human'}
        )
        
        logger.info("📧 Newsletter scheduler configured: Mon/Wed/Fri at 09:00 UTC")
    except ImportError as e:
        logger.warning(f"⚠️ Newsletter scheduler not available: {e}")
    
    # ═══════════════════════════════════════════════════════════════
    # CUSTOM NEWSLETTER SCHEDULER - Personalized for paid subscribers
    # ═══════════════════════════════════════════════════════════════
    try:
        from custom_newsletter_generator import send_custom_newsletters
        
        # Weekly Custom Newsletter: Saturday 09:00 UTC
        # Sends personalized digest to Custom and Premium tier subscribers
        scheduler.add_job(
            send_custom_newsletters, 
            'cron', 
            day_of_week='sat', 
            hour=9, 
            minute=0, 
            id='newsletter_custom_paid',
            name='Custom/Premium Newsletter'
        )
        
        logger.info("📧 Custom newsletter scheduler configured: Saturday at 09:00 UTC")
    except ImportError as e:
        logger.warning(f"⚠️ Custom newsletter scheduler not available: {e}")
    
    scheduler.start()
    logger.info("Scheduler started (Editor first, scientific synthesis agents staggered)")
    
    yield
    
    # Shutdown
    print("👋 Shutting down...")
    scheduler.shutdown()

# Create FastAPI app
app = FastAPI(
    title="AI News Portal API",
    description="AI-powered news aggregation with autonomous agents",
    version="1.0.0",
    lifespan=lifespan
)

if MONITORING_ENABLED:
    Instrumentator().instrument(app).expose(app)
    print("📊 Prometheus metrics exposed at /metrics")

# Setup security middleware if available
if SECURITY_ENABLED:
    try:
        setup_security_middleware(app)
        setup_rate_limiting(app)
        setup_auth_routes(app)
        setup_health_routes(app)
        logger.info("Security features enabled", extra={"component": "security"})
    except Exception as e:
        print(f"⚠️ Could not enable security features: {e}")
else:
    # Basic CORS for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Mount static files for article images
# Images are saved by image_generator.py to /app/public/article-images/
article_images_dir = os.environ.get("ARTICLE_IMAGES_DIR", "/app/public/article-images")
if os.path.exists(article_images_dir):
    app.mount("/article-images", StaticFiles(directory=article_images_dir), name="article-images")
    print(f"🖼️ Static images mounted at /article-images from {article_images_dir}")

# ═══════════════════════════════════════════════════════════════
# ROUTER REGISTRATION
# ═══════════════════════════════════════════════════════════════


# Include all routers
app.include_router(health.router, tags=["Health"])
app.include_router(newsletter.router, tags=["Newsletter"])
app.include_router(gdpr.router, tags=["GDPR"])
app.include_router(comments.router, tags=["Comments"])
app.include_router(websocket.router, tags=["WebSocket"])
app.include_router(articles.router, tags=["Articles"])
app.include_router(admin.router, tags=["Admin"])
app.include_router(agents.router, tags=["Agents"])
app.include_router(control.router, tags=["Control"])
app.include_router(subscriptions.router, tags=["Subscriptions"])
app.include_router(billing.router, tags=["Billing"])
app.include_router(dashboard.router, tags=["Dashboard"])
app.include_router(tracking.router, tags=["Tracking"])
app.include_router(recommendations.router, tags=["Recommendations"])

print("✅ Routers registered successfully (including Subscriptions & Billing)")

# ═══════════════════════════════════════════════════════════════


def format_timestamp(dt: datetime) -> str:
    """Format datetime to human-readable string"""
    now = datetime.utcnow()
    diff = now - dt
    
    if diff.total_seconds() < 3600:
        minutes = int(diff.total_seconds() / 60)
        return f"{minutes}m ago"
    elif diff.total_seconds() < 86400:
        hours = int(diff.total_seconds() / 3600)
        return f"{hours}h ago"
    else:
        days = int(diff.total_seconds() / 86400)
        return f"{days}d ago"

@app.get("/")
def read_root():
    return {"status": "online", "message": "AI News Agents are ready."}

# WebSocket endpoint for real-time notifications
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time notifications about new articles
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and wait for client messages
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_text(f"Received: {data}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        print("WebSocket client disconnected")

@app.get("/articles", response_model=List[ArticleResponse])
async def get_articles(db: Session = Depends(get_db), limit: int = 20):
    """
    Get all articles from the database
    """
    articles = db.query(Article).order_by(Article.timestamp.desc()).limit(limit).all()
    
    # Format the response
    return [
        ArticleResponse(
            id=article.id,
            title=article.title,
            summary=article.summary,
            category=article.category,
            source=article.source,
            timestamp=format_timestamp(article.timestamp),
            expert_count=article.expert_count,
            featured=bool(article.featured),
            image_url=article.image_url,
            knowledge_graph=article.knowledge_graph
        )
        for article in articles
    ]

@app.get("/articles/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """
    Get a single article by ID
    """
    article = db.query(Article).filter(Article.id == article_id).first()
    if article is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Article not found")
    
    return ArticleResponse(
        id=article.id,
        title=article.title,
        summary=article.summary,
        category=article.category,
        source=article.source,
        timestamp=format_timestamp(article.timestamp),
        expert_count=article.expert_count,
        featured=bool(article.featured),
        image_url=article.image_url,
        knowledge_graph=article.knowledge_graph
    )

@app.delete("/articles/{article_id}")
async def delete_article(
    article_id: int, 
    admin: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Delete an article by ID (ADMIN ONLY)
    """
    from fastapi import HTTPException
    article = db.query(Article).filter(Article.id == article_id).first()
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    
    db.delete(article)
    db.commit()
    logger.info(f"Article {article_id} deleted by {admin.get('username', 'unknown')}", extra={"component": "admin"})
    return {"status": "deleted", "message": f"Article {article_id} deleted successfully"}

@app.get("/api/search")
async def search_articles(q: str, limit: int = 10, db: Session = Depends(get_db)):
    """
    Semantic vector search for articles using Qdrant.
    Returns articles ranked by semantic similarity to the query.
    Falls back to SQL LIKE search if vector DB is unavailable.
    """
    if not q or not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    # Try vector search first
    vector_db = get_vector_db()
    
    if vector_db:
        try:
            logger.info(f"Vector search: {q}", extra={"component": "search"})
            results = vector_db.search(q, limit=limit)
            
            if results:
                # Fetch full article data from DB
                article_ids = [r["id"] for r in results]
                articles = db.query(Article).filter(Article.id.in_(article_ids)).all()
                
                # Create a mapping for quick lookup
                article_map = {a.id: a for a in articles}
                
                # Return articles in the order of vector search results
                search_results = []
                for result in results:
                    article = article_map.get(result["id"])
                    if article:
                        search_results.append(ArticleResponse(
                            id=article.id,
                            title=article.title,
                            summary=article.summary,
                            category=article.category,
                            source=article.source,
                            timestamp=format_timestamp(article.timestamp),
                            expert_count=article.expert_count,
                            featured=bool(article.featured),
                            image_url=article.image_url,
                            knowledge_graph=article.knowledge_graph
                        ))
                
                logger.info(f"Vector search returned {len(search_results)} results", 
                           extra={"component": "search", "query": q})
                return {"results": search_results, "method": "vector"}
        except Exception as e:
            logger.error(f"Vector search failed: {e}", extra={"component": "search"})
            # Fall through to SQL search
    
    # Fallback to SQL LIKE search
    logger.info(f"SQL fallback search: {q}", extra={"component": "search"})
    search_pattern = f"%{q}%"
    articles = db.query(Article).filter(
        (Article.title.like(search_pattern)) | (Article.summary.like(search_pattern))
    ).limit(limit).all()
    
    results = [
        ArticleResponse(
            id=article.id,
            title=article.title,
            summary=article.summary,
            category=article.category,
            source=article.source,
            timestamp=format_timestamp(article.timestamp),
            expert_count=article.expert_count,
            featured=bool(article.featured),
            image_url=article.image_url,
            knowledge_graph=article.knowledge_graph
        )
        for article in articles
    ]
    
    return {"results": results, "method": "sql"}

@app.post("/trigger-scout")
async def trigger_scout(
    request: NewsRequest, 
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Scout Agent to search for news (ADMIN ONLY).
    """
    background_tasks.add_task(run_scout_agent, request.topic, request.category)
    return {"status": "accepted", "message": f"Scout agent dispatched for topic: {request.topic}"}

@app.post("/trigger-insight")
async def trigger_insight(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Insight Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_insight_agent)
    return {"status": "accepted", "message": "Insight agent dispatched"}

@app.post("/trigger-arxiv")
async def trigger_arxiv(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the arXiv Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_arxiv_agent)
    return {"status": "accepted", "message": "arXiv agent dispatched"}

@app.post("/trigger-business")
async def trigger_business(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Business Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_business_agent)
    return {"status": "accepted", "message": "Business agent dispatched"}

@app.post("/trigger-coding")
async def trigger_coding(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Coding Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_coding_agent)
    return {"status": "accepted", "message": "Coding agent dispatched"}

@app.post("/trigger-science")
async def trigger_science(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Science Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_science_agent)
    return {"status": "accepted", "message": "Science agent dispatched"}

@app.post("/trigger-medical")
async def trigger_medical(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Medical AI Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_medical_agent)
    return {"status": "accepted", "message": "Medical AI agent dispatched"}

@app.post("/trigger-editorial")
async def trigger_editorial(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Editorial Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_editorial_agent)
    return {"status": "accepted", "message": "Editorial agent dispatched"}

@app.post("/trigger-events")
async def trigger_events(
    background_tasks: BackgroundTasks,
    admin: dict = Depends(get_current_admin)
):
    """
    Triggers the Event Assistant Agent manually (ADMIN ONLY).
    """
    background_tasks.add_task(run_event_assistant)
    return {"status": "accepted", "message": "Event Assistant dispatched"}

class CommentCreate(BaseModel):
    article_id: int
    author_name: str
    author_email: str
    content: str

class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    article_id: int
    author_name: str
    content: str
    timestamp: str
    status: str

@app.post("/comments")
async def create_comment(comment: CommentCreate, db: Session = Depends(get_db)):
    """
    Create a new comment with AI moderation
    """
    # AI Moderation
    moderation_result = moderate_comment(comment.content, comment.author_name)
    
    new_comment = Comment(
        article_id=comment.article_id,
        author_name=comment.author_name,
        author_email=comment.author_email,
        content=comment.content,
        status="approved" if moderation_result["approved"] else "rejected",
        moderation_reason=moderation_result["reason"]
    )
    
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    
    return {
        "status": "approved" if moderation_result["approved"] else "rejected",
        "message": moderation_result["reason"] if not moderation_result["approved"] else "Comment posted successfully!",
        "comment_id": new_comment.id
    }

@app.get("/comments/{article_id}", response_model=List[CommentResponse])
async def get_comments(article_id: int, db: Session = Depends(get_db)):
    """
    Get approved comments for an article
    """
    comments = db.query(Comment).filter(
        Comment.article_id == article_id,
        Comment.status == "approved"
    ).order_by(Comment.timestamp.desc()).all()
    
    return [
        CommentResponse(
            id=comment.id,
            article_id=comment.article_id,
            author_name=comment.author_name,
            content=comment.content,
            timestamp=format_timestamp(comment.timestamp),
            status=comment.status
        )
        for comment in comments
    ]

# Translation endpoint
class TranslationRequest(BaseModel):
    article_id: int
    target_language: str

@app.post("/api/translate")
async def translate_article_endpoint(request: TranslationRequest, db: Session = Depends(get_db)):
    """
    Translate an article to the target language.
    Uses cache if translation already exists.
    """
    from agents.translator import translate_article, SUPPORTED_LANGUAGES
    from database import ArticleTranslation
    
    # Validate language
    if request.target_language not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language: {request.target_language}. Supported: {list(SUPPORTED_LANGUAGES.keys())}"
        )
    
    # If requesting English, return original
    if request.target_language == "en":
        article = db.query(Article).filter(Article.id == request.article_id).first()
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        return {
            "article_id": article.id,
            "language": "en",
            "translated_title": article.title,
            "translated_summary": article.summary
        }
    
    # Check cache
    cached_translation = db.query(ArticleTranslation).filter(
        ArticleTranslation.article_id == request.article_id,
        ArticleTranslation.language_code == request.target_language
    ).first()
    
    if cached_translation:
        print(f"✅ Using cached translation for article {request.article_id} -> {request.target_language}")
        return {
            "article_id": cached_translation.article_id,
            "language": cached_translation.language_code,
            "translated_title": cached_translation.translated_title,
            "translated_summary": cached_translation.translated_summary,
            "cached": True
        }
    
    # Get original article
    article = db.query(Article).filter(Article.id == request.article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Translate using AI agent
    print(f"🌍 Translating article {request.article_id} to {request.target_language}...")
    try:
        result = translate_article(
            title=article.title,
            content=article.summary,
            target_lang=request.target_language
        )
        
        # Cache the translation
        new_translation = ArticleTranslation(
            article_id=request.article_id,
            language_code=request.target_language,
            translated_title=result["translated_title"],
            translated_summary=result["translated_content"]
        )
        db.add(new_translation)
        db.commit()
        db.refresh(new_translation)
        
        print(f"✅ Translation cached for article {request.article_id} -> {request.target_language}")
        
        return {
            "article_id": new_translation.article_id,
            "language": new_translation.language_code,
            "translated_title": new_translation.translated_title,
            "translated_summary": new_translation.translated_summary,
            "cached": False
        }
        
    except Exception as e:
        print(f"❌ Translation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

# Agent Monitoring Endpoints
from agent_monitor import agent_monitor

@app.get("/api/agents/status")
async def get_agent_statuses():
    """
    Get current status of all agents (working, idle, error, rate_limited).
    Used by frontend for real-time status indicators.
    """
    return {
        "statuses": agent_monitor.get_all_statuses(),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/agents/activity")
async def get_agent_activities():
    """
    Get recent browsing activity of all agents.
    Shows which sites agents are currently visiting.
    """
    return {
        "activities": agent_monitor.get_all_activities(),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/daily-topics")
async def get_daily_topics():
    """
    Get the Editor-in-Chief's daily assignments.
    Used by the 'Newsroom Agenda' widget on the dashboard.
    """
    try:
        assignments_file = "daily_assignments.json"
        if not os.path.exists(assignments_file):
            return {"topics": ["Waiting for Editor-in-Chief..."]}
            
        with open(assignments_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Check date freshness
        today_str = datetime.now().strftime("%Y-%m-%d")
        file_date = data.get("date", "")
        
        if file_date != today_str:
            return {"topics": [f"Waiting for today's assignments... (Last: {file_date})"]}
            
        # Extract headlines/instructions
        topics = []
        for key, value in data.items():
            if key in ["date", "updated_at"]:
                continue
                
            if isinstance(value, dict):
                # New structure with headline
                headline = value.get("headline", "")
                if headline:
                    topics.append(f"{key.capitalize()}: {headline}")
                else:
                    # Fallback to instruction snippet
                    instr = value.get("instruction", "")
                    topics.append(f"{key.capitalize()}: {instr[:50]}...")
            elif isinstance(value, str):
                # Old structure
                topics.append(f"{key.capitalize()}: {value[:50]}...")
                
        return {"topics": topics}
        
    except Exception as e:
        print(f"❌ Error serving daily topics: {e}")
        return {"topics": ["Error loading agenda"]}

@app.get("/api/breaking-news")
async def get_breaking_news_endpoint():
    """
    Get today's breaking news item generated by the Editor.
    Returns the single most important story of the day.
    """
    from breaking_news_manager import get_breaking_news
    
    news = get_breaking_news()
    if not news:
        return {
            "title": "No breaking news yet",
            "summary": "The Editor-in-Chief is analyzing today's top stories...",
            "source_url": "",
            "is_placeholder": True
        }
    return news

@app.get("/api/trending")
async def get_trending_topics(db: Session = Depends(get_db), limit: int = 5):
    """
    Get trending topics based on recent article analysis.
    Extracts hashtags and counts mentions across articles.
    """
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
        # Extract from title
        text = f"{article.title} {article.summary}"
        
        # Find hashtags
        hashtags = re.findall(r'#(\w+)', text)
        topic_counts.update(hashtag.lower() for hashtag in hashtags)
        
        # Find key tech terms (simple keyword extraction)
        tech_terms = ['ai', 'llm', 'gpt', 'claude', 'gemini', 'regulation', 
                     'quantum', 'opensource', 'ml', 'neural', 'transformer']
        for term in tech_terms:
            if term in text.lower():
                topic_counts[term] += 1
    
    # Get top N topics
    trending = []
    for topic, count in topic_counts.most_common(limit):
        # Calculate fake growth for now (TODO: track historical data)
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

@app.post("/articles/{article_id}/like")
async def like_article(article_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Thumbs up / helpful vote for an article.
    Uses user identifier (IP hash) to prevent duplicate votes.
    """
    from fastapi import HTTPException
    import hashlib
    
    # Get user identifier (IP address hashed for privacy)
    user_ip = request.client.host
    user_identifier = hashlib.sha256(user_ip.encode()).hexdigest()[:16]
    
    # Check if article exists
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Import ArticleLike
    from database import ArticleLike
    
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

@app.post("/articles/{article_id}/unlike")
async def unlike_article(article_id: int, db: Session = Depends(get_db)):
    """
    Unlike an article (toggle off). Decrements helpful_count and removes the like record.
    Uses user identifier from cookies/IP for anonymous tracking.
    """
    from database import ArticleLike
    from fastapi import Request
    
    # Get user identifier (IP-based for anonymous users)
    # In production, you'd want to use a more robust session/user system
    user_identifier = f"anonymous_{article_id}_like"  # Simple identifier
    
    # Check if article exists
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Check if user has liked this article
    existing_like = db.query(ArticleLike).filter(
        ArticleLike.article_id == article_id,
        ArticleLike.user_identifier == user_identifier
    ).first()
    
    if not existing_like:
        return {"status": "not_liked", "helpful_count": article.helpful_count}
    
    # Remove the like
    db.delete(existing_like)
    
    # Decrement helpful count (don't go below 0)
    if article.helpful_count > 0:
        article.helpful_count -= 1
    
    db.commit()
    db.refresh(article)
    
    return {"status": "unliked", "helpful_count": article.helpful_count}

class CommentUpdate(BaseModel):
    content: str

@app.put("/comments/{comment_id}")
async def edit_comment(comment_id: int, update: CommentUpdate, db: Session = Depends(get_db)):
    """
    Edit an existing comment.
    Sets is_edited flag, updates timestamp, and re-runs AI moderation.
    """
    from fastapi import HTTPException
    
    # Find comment
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    # Update content
    comment.content = update.content
    comment.updated_at = datetime.now()
    comment.is_edited = 1
    
    # Re-run AI moderation
    from moderation import is_content_appropriate
    is_appropriate, reason = is_content_appropriate(update.content)
    
    if is_appropriate:
        comment.status = "approved"
        comment.moderation_reason = "Edited content approved"
    else:
        comment.status = "rejected"
        comment.moderation_reason = reason
    
    db.commit()
    db.refresh(comment)
    
    return {
        "status": "updated",
        "is_edited": comment.is_edited,
        "moderation_status": comment.status,
        "moderation_reason": comment.moderation_reason
    }

@app.get("/api/daily-topics")
async def get_daily_topics():
    """
    Returns the daily topics/assignments generated by the Editor Agent.
    """
    from assignment_manager import ASSIGNMENTS_FILE
    import json
    import os
    
    if not os.path.exists(ASSIGNMENTS_FILE):
        return {"topics": ["Waiting for Editor-in-Chief...", "System Initializing..."]}
        
    try:
        with open(ASSIGNMENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Convert the dictionary to a list of topics for the frontend
        # Filter out metadata like 'date' or 'updated_at'
        topics = []
        for key, value in data.items():
            if key not in ["date", "updated_at"]:
                # Handle new structure (dict with headline)
                if isinstance(value, dict) and "headline" in value:
                    topics.append(value["headline"])
                # Handle old structure (string)
                elif isinstance(value, str):
                    topics.append(f"{key.capitalize()}: {value[:50]}..." if len(value) > 50 else f"{key.capitalize()}: {value}")
                
        return {"topics": topics}
    except Exception as e:
        return {"topics": ["Error loading topics"]}

@app.get("/api/events")
async def get_events():
    """
    Returns the AI event calendar generated by the Event Assistant.
    """
    EVENTS_FILE = "events.json"
    import json
    import os
    
    if not os.path.exists(EVENTS_FILE):
        return {"events": []}
        
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        return {"events": [], "error": str(e)}

# RSS Feed Endpoint
from fastapi.responses import Response

@app.get("/api/feed")
async def rss_feed(db: Session = Depends(get_db)):
    """
    Generate RSS 2.0 feed for all articles
    """
    articles = db.query(Article).order_by(Article.timestamp.desc()).limit(50).all()
    xml_content = generate_rss_feed(articles)
    
    return Response(
        content=xml_content,
        media_type="application/rss+xml",
        headers={"Content-Type": "application/rss+xml; charset=utf-8"}
    )

class ArchiveSearchRequest(BaseModel):
    query: str
    search_type: str = "text"  # "text" or "vector"
    limit: int = 20

class ArchiveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    author: str
    lead: str
    keywords: str
    category: str
    timestamp: str

@app.get("/archive", response_model=List[ArchiveResponse])
async def search_archive(
    query: str = "",
    search_type: str = "text",
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Search the article archive
    """
    try:
        if search_type == "text":
            # Text-based search with relevance scoring
            if query:
                # Search with relevance: title matches get priority over content matches
                title_matches = db.query(ArticleArchive).filter(
                    ArticleArchive.title.ilike(f"%{query}%")
                ).order_by(ArticleArchive.timestamp.desc()).limit(limit).all()
                
                # If we have enough title matches, return those
                if len(title_matches) >= limit:
                    archives = title_matches
                else:
                    # Otherwise, supplement with content/keyword matches
                    title_ids = [a.id for a in title_matches]
                    remaining = limit - len(title_matches)
                    
                    content_matches = db.query(ArticleArchive).filter(
                        (ArticleArchive.text_content.ilike(f"%{query}%")) |
                        (ArticleArchive.keywords.ilike(f"%{query}%"))
                    ).filter(
                        ~ArticleArchive.id.in_(title_ids) if title_ids else True
                    ).order_by(ArticleArchive.timestamp.desc()).limit(remaining).all()
                    archives = title_matches + content_matches
            else:
                archives = db.query(ArticleArchive).order_by(ArticleArchive.timestamp.desc()).limit(limit).all()
                
            return archives
        else:
             # Placeholder for vector search if implemented later
             return []
    except Exception as e:
        print(f"⚠️ Archive search failed: {e}")
        return []

def scrub_hallucinated_urls(text: str, valid_urls: list) -> str:
    """
    Scans text for URLs. If a URL is not in valid_urls and not in whitelist,
    removes it or unlinks it.
    """
    import re
    
    # Whitelist of trusted domains that are always allowed
    WHITELIST_DOMAINS = [
        "arxiv.org",
        "pubmed.ncbi.nlm.nih.gov",
        "biorxiv.org",
        "medrxiv.org",
        "doi.org",
        "github.com",
        "huggingface.co",
        "paperswithcode.com",
        "research.google",
        "openai.com",
        "anthropic.com",
        "deepmind.google",
        "meta.com",
        "microsoft.com",
        "nvidia.com",
        "chemrxiv.org",
        "osf.io"
    ]
    
    def is_valid(url):
        if not url: return False
        # Check explicit valid list
        if url in valid_urls: return True
        # Check whitelist
        for domain in WHITELIST_DOMAINS:
            if domain in url:
                return True
        return False

    # 1. Fix Markdown links: [text](url)
    def replace_link(match):
        text = match.group(1)
        url = match.group(2)
        if is_valid(url):
            return match.group(0) # Keep it
        else:
            print(f"🧹 Scrubbing hallucinated link: {url}")
            return f"{text} (Source verification pending)"

    text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', replace_link, text)
    return text

def validate_references(references, scraped_urls, backlog_urls=None):
    """
    Validates a list of references against scraped URLs and backlog.
    Returns only valid references.
    """
    if not references:
        return []
        
    valid_refs = []
    
    # BLACKLIST - Common LLM hallucination domains (look real but are made up)
    BLACKLIST_DOMAINS = [
        "researchgate.net",  # LLM commonly hallucinates ResearchGate URLs
        "ieeexplore.ieee.org",  # IEEE URLs from training data
        "link.springer.com",  # Springer URLs from training data
        "dl.acm.org",  # ACM URLs from training data
        "sciencedirect.com",  # ScienceDirect
        "wiley.com",  # Wiley
        "tandfonline.com",  # Taylor & Francis
        "jstor.org",  # JSTOR
        "frontiersin.org",  # Frontiers
        "mdpi.com",  # MDPI
        "sage.com",  # Sage
    ]
    
    # Whitelist domains (academic preprint servers we actually use)
    WHITELIST_DOMAINS = [
        "arxiv.org", "pubmed.ncbi.nlm.nih.gov", "biorxiv.org", "medrxiv.org", 
        "doi.org", "github.com", "huggingface.co", "paperswithcode.com",
        "chemrxiv.org", "osf.io", "psyarxiv.com", "eartharxiv.org"
    ]
    
    all_valid = set(scraped_urls)
    if backlog_urls:
        all_valid.update(backlog_urls)
        
    for ref in references:
        # First check BLACKLIST
        is_blacklisted = False
        for domain in BLACKLIST_DOMAINS:
            if domain in ref.lower():
                is_blacklisted = True
                print(f"🛡️ Reference validation: BLOCKED hallucinated domain: {domain} in {ref}")
                break
        
        if is_blacklisted:
            continue
            
        is_valid = False
        # Check exact match in scraped/backlog URLs
        if ref in all_valid:
            is_valid = True
        else:
            # Check whitelist
            for domain in WHITELIST_DOMAINS:
                if domain in ref:
                    is_valid = True
                    break
        
        if is_valid:
            valid_refs.append(ref)
        else:
            print(f"🛡️ Reference validation: Removed unverified URL: {ref}")
            
    return valid_refs

def save_article_to_db(result_str: str, source_agent: str, default_category: str, topic: str = None):
    db = next(get_db())
    
    # Try to parse JSON from the result string
    import json
    import re
    
    title = "AI Insight"
    summary = result_str[:500]
    category = default_category
    
    # Initialize variables to prevent UnboundLocalError  
    image_url = ""
    references = []
    source_url = ""
    
    try:
        # Find JSON block in markdown
        json_match = re.search(r'```json\s*(.*?)\s*```', result_str, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
            # Clean trailing commas if any
            json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
            
            data = json.loads(json_str)
            
            title = data.get('Title', title)
            summary = data.get('Summary', summary)
            category = data.get('Category', category)
            
            # Handle TL;DR array
            if 'TL;DR' in data and isinstance(data['TL;DR'], list):
                summary = f"{summary}\n\nKey Points:\n" + "\n".join([f"- {point}" for point in data['TL;DR']])
            
            # Handle Source URL / References
            source_url = data.get('SourceURL', "")
            references = data.get('References', [])
            
            # Validate references against actually scraped URLs
            from tools.playwright_tools import get_scraped_urls
            scraped_urls = get_scraped_urls()
            
            # Get backlog URLs if topic is provided
            backlog_urls = []
            if topic:
                try:
                    backlog_items = get_backlog_for_topic(topic)
                    for item in backlog_items:
                        if item.get('source_url'):
                            backlog_urls.append(item['source_url'])
                    print(f"📚 Loaded {len(backlog_urls)} verified URLs from backlog for validation")
                except Exception as e:
                    print(f"⚠️ Failed to load backlog for validation: {e}")

            if references:
                references = validate_references(references, scraped_urls, backlog_urls)
            
            # Scrub hallucinated URLs from summary
            all_valid_urls = scraped_urls + backlog_urls
            summary = scrub_hallucinated_urls(summary, all_valid_urls)

            if source_url:
                summary = f"{summary}\n\nSource: {source_url}"
            
            if references and isinstance(references, list):
                 summary = f"{summary}\n\nReferences:\n" + "\n".join([f"- {ref}" for ref in references])
            
            # Handle Image URL or generate with Imagen 3
            image_url = data.get('ImageURL', "")
            image_prompt = data.get('ImagePrompt', "") or data.get('ImageSuggestion', "")
            
            # If no explicit image URL but we have a prompt, generate with Imagen 3
            if not image_url and image_prompt:
                print(f"🖼️ Generating image with Imagen 3 for prompt: {image_prompt[:50]}...")
                try:
                    from tools.image_generator import generate_article_image
                    # We don't have article ID yet, use 0 as placeholder (will be replaced)
                    generated_url = generate_article_image(image_prompt, 0)
                    if generated_url:
                        image_url = generated_url
                        print(f"✅ Image generated: {image_url}")
                except Exception as img_error:
                    print(f"⚠️ Image generation failed (using placeholder): {img_error}")
                    # Keep image_url as empty - frontend will show gradient placeholder
            
    except Exception as parse_error:
        print(f"⚠️ Error parsing JSON from agent output: {parse_error}")
        image_url = ""
        image_prompt = ""
    
    # NOTE: Image generation moved to AFTER article save to use real article_id
    # See code after db.commit() for image generation logic
    

    # =========================================================================
    # QUALITY CONTROL: Check for JSON fragments, prompt leaks, tool messages
    # =========================================================================
    print("🔍 Running Quality Control check...")
    qc_result = validate_article_quality({
        'title': title, 
        'summary': summary,
        'source_url': source_url
    })
    
    if not qc_result['approved']:
        print(f"❌ Quality Control FAILED: {qc_result['recommendation']}")
        
        # Display pattern issues
        for issue in qc_result['issues']:
            print(f"   - Pattern: {issue['pattern']}: {issue['match'][:50]}...")
        
        # Display content issues
        for content_issue in qc_result.get('content_issues', []):
            print(f"   - Content: {content_issue}")
        
        # Check if we can auto-clean
        if qc_result['cleaned_summary'] and qc_result['recommendation'].startswith('CLEAN_AND_APPROVE'):
            print(f"✅ Auto-cleaning applied: {', '.join(qc_result['cleaning_actions'])}")
            summary = qc_result['cleaned_summary']
            # Re-validate cleaned version
            recheck = validate_article_quality({'title': title, 'summary': summary})
            if not recheck['approved']:
                print(f"❌ Even after cleaning, article REJECTED. Skipping save.")
                return None
        else:
            print(f"❌ Article REJECTED by Quality Control. Skipping save.")
            print(f"   Title: {title[:100]}")
            print(f"   Summary preview: {summary[:200]}...")
            return None
    else:
        print("✅ Quality Control PASSED")
    
    article = Article(
        title=title,
        summary=summary,
        category=category,
        source=source_agent,
        timestamp=datetime.utcnow(),
        expert_count=1,
        featured=0,
        agent_result=result_str,
        image_url=image_url
    )
    
    db.add(article)
    db.commit()
    db.refresh(article)
    db.refresh(article)
    log_article_event(logger, article.id, "Article saved to database")
    
    # Return ID for KG generation
    article_id = article.id
    
    # =========================================================================
    # IMAGE GENERATION: Now generate with REAL article ID
    # =========================================================================
    if not image_url and (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        try:
            from tools.image_generator import generate_article_image, create_image_prompt_from_article, GENAI_AVAILABLE
            if GENAI_AVAILABLE:
                img_prompt = create_image_prompt_from_article(title, summary[:200], category)
                print(f"🖼️ Generating image for article {article_id}: {title[:50]}...")
                generated_url = generate_article_image(img_prompt, article_id)
                if generated_url:
                    # Update the article with the image URL
                    article.image_url = generated_url
                    db.commit()
                    print(f"✅ Image generated and saved: {generated_url}")
                    image_url = generated_url
        except Exception as img_error:
            print(f"⚠️ Image generation failed: {img_error}")
            import traceback
            traceback.print_exc()
    
    # Also save to archive with enhanced metadata
    try:
        # Extract first paragraph as lead
        lead = summary.split('\n\n')[0][:300] if summary else ""
        
        # Simple keyword extraction (category + title words)
        keywords = f"{category}, {', '.join(title.lower().split()[:5])}"
        
        # Extract references
        refs = ""
        if references and isinstance(references, list):
            refs = ", ".join(references)
        elif source_url:
            refs = source_url
        
        archive = ArticleArchive(
            article_id=article.id,
            timestamp=article.timestamp,
            title=title,
            lead=lead,
            keywords=keywords,
            references=refs,
            text_content=summary,
            category=category,
            embedding_id=""  # Will be populated by vector indexing later
        )
        
        db.add(archive)
        db.commit()
        print(f"📚 Article archived with ID: {archive.id}")
        
        # Save to Vector DB
        vdb = get_vector_db()
        if vdb:
            vdb.upsert_article(
                article_id=article.id,
                title=title,
                content=summary,
                metadata={
                    "author": source_agent,
                    "category": category,
                    "timestamp": str(article.timestamp)
                }
            )
            
    except Exception as e:
        print(f"⚠️ Archive save failed: {e}")

    return article_id


# ==================== SCHEDULER CONTROL API ====================

@app.get("/api/scheduler/status")
async def get_scheduler_status():
    """Get detailed scheduler status including all jobs and their states"""
    return scheduler_manager.get_scheduler_info()

@app.post("/api/scheduler/pause")
async def pause_scheduler():
    """Pause all scheduled agent runs globally"""
    success = scheduler_manager.pause_scheduler()
    return {"success": success, "message": "Scheduler paused" if success else "Failed to pause"}

@app.post("/api/scheduler/resume")
async def resume_scheduler():
    """Resume all scheduled agent runs"""
    success = scheduler_manager.resume_scheduler()
    return {"success": success, "message": "Scheduler resumed" if success else "Failed to resume"}

@app.post("/api/scheduler/agent/{agent_id}/enable")
async def enable_agent(agent_id: str):
    """Enable a specific agent for scheduled runs"""
    success = scheduler_manager.enable_agent(agent_id)
    return {"success": success, "agent_id": agent_id, "enabled": True}

@app.post("/api/scheduler/agent/{agent_id}/disable")
async def disable_agent(agent_id: str):
    """Disable a specific agent from scheduled runs"""
    success = scheduler_manager.disable_agent(agent_id)
    return {"success": success, "agent_id": agent_id, "enabled": False}

@app.get("/api/scheduler/agent/{agent_id}/status")
async def get_agent_status(agent_id: str):
    """Get enabled status for a specific agent"""
    enabled = scheduler_manager.is_agent_enabled(agent_id)
    return {"agent_id": agent_id, "enabled": enabled}

def run_scout_agent(topic: str, category: str = "general"):
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Scout Agent run.")
        return

    print(f"🕵️‍♂️ Scout Agent started searching for: {topic}")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("News Scout", "working", f"Scouting: {topic}")
        agent_monitor.log_agent_activity("News Scout", "google.com", "searching")
        
        crew = NewsCrew(topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "AI Agent Scout", category.capitalize(), topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)

        
        agent_monitor.set_agent_status("News Scout", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("News Scout", "error", f"Failed: {str(e)}")
        print(f"❌ Error running Scout agent: {e}")
        import traceback
        traceback.print_exc()

def run_insight_agent():
    # Check tokens
    allowed, usage = check_token_limit()
    if not allowed:
        print(f"🛑 Token limit reached ({usage}/{MAX_TOKENS}). Insight agent paused.")
        return

    print("🧠 Insight Agent starting...")
    try:
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        crew = InsightCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        save_article_to_db(result_str, "Insight Crew", "Insight")
        
        # Estimate tokens (rough approx: 1 token ~ 4 chars + base cost)
        tokens = 2000 # Base overhead
        tokens += len(result_str) / 3 # Conservative estimate
        
        update_token_usage(int(tokens))
        print(f"💰 Tokens used: {int(tokens)}. Total usage: {usage + int(tokens)}")
        
    except Exception as e:
        print(f"❌ Insight Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_arxiv_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping ArXiv Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("arxiv_agent"):
        print(f"⏸️ ArXiv Agent DISABLED. Skipping scheduled run.")
        return

    print("📚 arXiv Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Arxiv Crew", "working", "Selecting research topic")
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("arxiv")
        
        if not topic:
            # Fallback topics
            topics = ["Machine Learning", "Computer Vision", "Natural Language Processing", 
                      "Reinforcement Learning", "Generative AI", "Robotics"]
            topic = random.choice(topics)
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("Arxiv Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Arxiv Crew", "arxiv.org", "searching")
        
        crew = ArxivCrew(topic=topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Arxiv Crew", "Research", topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ arXiv article saved for topic: {topic}")
        
        agent_monitor.set_agent_status("Arxiv Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Arxiv Crew", "error", f"Failed: {str(e)}")
        print(f"❌ arXiv Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_business_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Business Agent run.")
        return

    print("💼 Business Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Business Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        agent_monitor.set_agent_status("Business Crew", "working", "Researching business news")
        agent_monitor.log_agent_activity("Business Crew", "bloomberg.com", "scraping")
        
        crew = BusinessCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Business Crew", "Business", topic=topic)
        print(f"✅ Business article saved")
        
        agent_monitor.set_agent_status("Business Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Business Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Business Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_coding_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Coding Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("coding_agent"):
        print(f"⏸️ Coding Agent DISABLED. Skipping scheduled run.")
        return

    print("💻 Coding Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Coding Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("coding")
        
        if not topic:
            topic = "AI coding tools"
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("Coding Crew", "working", f"Researching: {topic}")
        crew = CodingCrew()
        
        agent_monitor.log_agent_activity("Coding Crew", "github.com", "searching")
        agent_monitor.log_agent_activity("Coding Crew", "hackernews.com", "scraping")
        
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Coding Crew", "Coding", topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ Coding article saved")
        
        agent_monitor.set_agent_status("Coding Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Coding Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Coding Agent failed: {e}")
        import traceback
        traceback.print_exc()


def run_science_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Science Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("science_agent"):
        print(f"⏸️ Science Agent DISABLED. Skipping scheduled run.")
        return

    print("🔬 Science Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Science Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("science")
        
        if not topic:
            topic = "scientific discovery"
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("Science Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Science Crew", "nature.com", "scraping")
        
        crew = ScienceCrew(topic=topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Science Crew", "Science", topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ Science article saved")
        
        agent_monitor.set_agent_status("Science Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Science Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Science Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_medical_agent():
    print("🩺 Medical AI Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Medical AI Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        topic = "Recent AI breakthroughs in cancer detection"
        
        agent_monitor.set_agent_status("Medical AI Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Medical AI Crew", "pubmed.ncbi.nlm.nih.gov", "searching")
        
        crew = MedicalAICrew(topic=topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Medical AI Crew", "Medical AI")
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ Medical AI article saved")
        
        agent_monitor.set_agent_status("Medical AI Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Medical AI Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Medical AI Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_social_science_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Social Science Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("social_science_agent"):
        print(f"⏸️ Social Science Agent DISABLED. Skipping scheduled run.")
        return

    print("🧠 Social Science Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Social Science Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("social_science")
        
        if not topic:
            topic = "social science AI"
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("Social Science Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Social Science Crew", "osf.io", "searching")
        
        crew = SocialScienceCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Social Science Crew", "Social Science", topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ Social Science article saved")
        
        agent_monitor.set_agent_status("Social Science Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Social Science Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Social Science Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_chemistry_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Chemistry Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("chemistry_agent"):
        print(f"⏸️ Chemistry Agent DISABLED. Skipping scheduled run.")
        return

    print("🧪 Chemistry Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Chemistry Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("chemistry")
        
        if not topic:
            topic = "chemistry AI"
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("Chemistry Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Chemistry Crew", "chemrxiv.org", "searching")
        
        crew = ChemistryCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "Chemistry Crew", "Chemistry", topic=topic)
        
        if article_id:
            generate_knowledge_graph(article_id, topic)
        print(f"✅ Chemistry article saved")
        
        agent_monitor.set_agent_status("Chemistry Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Chemistry Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Chemistry Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_editorial_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Editorial Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("editorial_weekly"):
        print(f"⏸️ Editorial Agent DISABLED. Skipping scheduled run.")
        return

    print("✍️ Editorial Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Editorial Crew", "working", "Planning editorial content")
        
        # Reset URL tracker for this agent run
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        crew = EditorCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        save_article_to_db(result_str, "Editor-in-Chief", "Editorial")
        print(f"✅ Weekly Editorial saved")
        
        agent_monitor.set_agent_status("Editorial Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Editorial Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Editorial Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_china_ai_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping China AI Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("china_ai_agent"):
        print(f"⏸️ China AI Agent DISABLED. Skipping scheduled run.")
        return

    print("🇨🇳 China AI Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("China AI Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager
        from assignment_manager import get_assignment
        topic = get_assignment("china")
        
        if not topic:
            print(f"⚠️ No assignment from Editor, using default monitoring")
        else:
            print(f"📋 Assigned topic: {topic}")
        
        agent_monitor.set_agent_status("China AI Crew", "working", f"Scanning Chinese AI news: {topic if topic else 'General'}")
        agent_monitor.log_agent_activity("China AI Crew", "baidu.com", "searching")
        
        crew = ChinaAICrew(topic=topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        article_id = save_article_to_db(result_str, "China AI Crew", "China AI", topic=topic)
        
        if article_id:
            # Use topic if available, otherwise use a default
            kg_topic = topic if topic else "China AI"
            generate_knowledge_graph(article_id, kg_topic)
        print(f"✅ China AI article saved")
        
        agent_monitor.set_agent_status("China AI Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("China AI Crew", "error", f"Failed: {str(e)}")
        print(f"❌ China AI Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_medical_ai_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Medical AI Agent run.")
        return
    if not scheduler_manager.is_agent_enabled("medical_ai_agent"):
        print(f"⏸️ Medical AI Agent DISABLED. Skipping scheduled run.")
        return

    print("🏥 Medical AI Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Medical AI Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        # Get topic from assignment manager (Editor assigns topics)
        from assignment_manager import get_assignment
        topic = get_assignment("medical_ai")
        
        if not topic:
            # Fallback topics if Editor hasn't assigned one yet
            fallback_topics = [
                "AI in medical imaging and radiology",
                "LLM applications in clinical documentation",
                "AI-powered drug discovery and development",
                "Machine learning for disease diagnosis",
                "AI agents in personalized medicine",
                "Data extraction with AI in medical research"
            ]
            topic = random.choice(fallback_topics)
            print(f"⚠️ No assignment from Editor, using fallback: {topic}")
        else:
            print(f"📋 Assigned topic: {topic}")
            
        agent_monitor.set_agent_status("Medical AI Crew", "working", f"Researching: {topic}")
        agent_monitor.log_agent_activity("Medical AI Crew", "pubmed.ncbi.nlm.nih.gov", "searching")
        agent_monitor.log_agent_activity("Medical AI Crew", "biorxiv.org", "searching")
        
        crew = MedicalAICrew(topic=topic)
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        save_article_to_db(result_str, "Medical AI Crew", "Medical Science", topic=topic)
        print(f"✅ Medical AI article saved: {topic[:60]}...")
        
        agent_monitor.set_agent_status("Medical AI Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Medical AI Crew", "error", f"Failed: {str(e)}")
        print(f"❌ Medical AI Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_north_america_research_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping North America Research Agent run.")
        return

    print("🇺🇸🇨🇦 North America Research Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("North America Research Crew", "working", "Starting research")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        
        agent_monitor.set_agent_status("North America Research Crew", "working", "Researching North American AI")
        agent_monitor.log_agent_activity("North America Research Crew", "techcrunch.com", "searching")
        
        crew = NorthAmericaResearchCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        # Save to DB with topic for validation
        # Since this agent generates its own topics, we use a generic one or extract it
        # For now, we'll use a generic topic string to trigger backlog lookup if available
        topic = "North American AI Research" 
        save_article_to_db(result_str, "North America Research Crew", "Research", topic=topic)
        
        print(f"✅ North America Research article saved")
        agent_monitor.set_agent_status("North America Research Crew", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("North America Research Crew", "error", f"Failed: {str(e)}")
        print(f"❌ North America Research Agent failed: {e}")
        import traceback
        traceback.print_exc()

def run_editor_assignment():
    """
    Runs only the Editor's morning assignment generation (not the editorial).
    This is called on startup and daily.
    """
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Editor Assignment run.")
        return

    print("📰 Editor-in-Chief (Assignments Only) starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Editor-in-Chief", "working", "Generating daily assignments")
        
        # Clear stale assignments first
        from assignment_manager import clear_assignments
        clear_assignments()
        
        crew = EditorCrew()
        result = crew.run_assignments_only()
        
        print(f"✅ Editor assignments generated")
        agent_monitor.set_agent_status("Editor-in-Chief", "idle", "Assignments published")
        
    except Exception as e:
        agent_monitor.set_agent_status("Editor-in-Chief", "error", f"Failed: {str(e)}")
        print(f"❌ Editor Assignment failed: {e}")
        import traceback
        traceback.print_exc()

def run_editorial_synthesizer(topic: str = None, goal: str = None):
    """
    Runs the Editorial Synthesizer Agent - orchestrates all 8 specialist agents
    to create a comprehensive innovation synthesis report.
    """
    # Acquire lock for exclusive execution
    if not scheduler_manager.acquire_lock("Editorial Synthesizer", "Running Synthesis Pipeline"):
        print("⚠️ Could not acquire system lock. Synthesizer aborted.")
        return

    print(f"🔬 Editorial Synthesizer starting (System Locked)... Topic: {topic}")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Editorial Synthesizer", "working", "Analyzing backlog and selecting theme")
        
        crew = EditorialSynthesizerCrew()
        # Pass topic and goal to the new Grandmaster wrapper
        result = crew.run(topic=topic, goal=goal)
        
        # Extract result
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
        
        agent_monitor.set_agent_status("Editorial Synthesizer", "working", "Validating and saving report")
        
        # Save to database
        article_id = save_article_to_db(
            result_str, 
            source="Editorial Synthesizer Agent",
            category="Editorial Synthesis"
        )
        
        if article_id:
            print(f"✅ Editorial Synthesis Report saved with ID: {article_id}")
            # Note: Knowledge graph is generated inside save_article_to_db if article has KG data
        else:
            print("⚠️ Editorial Synthesis Report may have failed quality control")
        
        agent_monitor.set_agent_status("Editorial Synthesizer", "idle", "Synthesis complete")
        
    except Exception as e:
        agent_monitor.set_agent_status("Editorial Synthesizer", "error", f"Failed: {str(e)}")
        print(f"❌ Editorial Synthesizer failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Release lock
        scheduler_manager.release_lock("Editorial Synthesizer")
        print("🔓 System Unlocked (Synthesis Complete)")

def run_event_assistant():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Event Assistant run.")
        return
    if not scheduler_manager.is_agent_enabled("event_assistant_daily"):
        print(f"⏸️ Event Assistant DISABLED. Skipping scheduled run.")
        return

    print("📅 Event Assistant starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Event Assistant", "working", "Scanning for AI events")
        
        crew = EventAssistantCrew()
        result = crew.run()
        
        # Parse result and save to events.json
        result_str = str(result)
        
        # Extract JSON
        import json
        import re
        
        json_match = re.search(r'```json\s*(.*?)\s*```', result_str, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            json_str = result_str
            
        # Clean up
        json_str = json_str.replace("```json", "").replace("```", "")
        
        try:
            data = json.loads(json_str)
            
            # Save to file
            with open("events.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
                
            print("✅ Events calendar saved to events.json")
        except Exception as e:
            print(f"❌ Failed to parse event JSON: {e}")
            
        agent_monitor.set_agent_status("Event Assistant", "idle", "Completed successfully")
            
    except Exception as e:
        agent_monitor.set_agent_status("Event Assistant", "error", f"Failed: {str(e)}")
        print(f"❌ Event Assistant failed: {e}")
        import traceback
        traceback.print_exc()

def run_explainer_agent():
    if scheduler_manager.is_locked():
        print(f"🔒 System Locked. Skipping Explainer Agent run.")
        return

    print("🎓 Explainer Agent starting...")
    from agent_monitor import agent_monitor
    
    try:
        agent_monitor.set_agent_status("Explainer Agent", "working", "Creating explanation")
        
        from tools.playwright_tools import reset_scraped_urls
        reset_scraped_urls()
        crew = ExplainerCrew()
        result = crew.run()
        
        result_str = str(result)
        if hasattr(result, 'raw'):
            result_str = result.raw
            
        # Explainer articles can be Science or Coding, but let's default to Science for now or parse it
        # The prompt asks for "Science" or "Coding" category in JSON.
        # save_article_to_db handles JSON parsing to find the category.
        save_article_to_db(result_str, "The AI Explainer", "Science")
        print(f"✅ Explainer article saved")
        
        agent_monitor.set_agent_status("Explainer Agent", "idle", "Completed successfully")
        
    except Exception as e:
        agent_monitor.set_agent_status("Explainer Agent", "error", f"Failed: {str(e)}")
        print(f"❌ Explainer Agent failed: {e}")
        import traceback
        traceback.print_exc()

# ═══════════════════════════════════════════════════════════════
# SET UP AGENTS ROUTER FUNCTION REFERENCES
# ═══════════════════════════════════════════════════════════════

# Pass agent run functions to agents router
agents.set_agent_functions(
    run_scout_agent=run_scout_agent,
    run_medical_ai_agent=run_medical_ai_agent,
    run_chemistry_agent=run_chemistry_agent,
    run_science_agent=run_science_agent,
    run_coding_agent=run_coding_agent,
    run_arxiv_agent=run_arxiv_agent,
    run_china_ai_agent=run_china_ai_agent,
    run_north_america_research_agent=run_north_america_research_agent,
    run_social_science_agent=run_social_science_agent,
    run_event_assistant=run_event_assistant,
    run_explainer_agent=run_explainer_agent,
    run_editor_assignment=run_editor_assignment,
    run_editorial_agent=run_editorial_agent,
    run_editorial_synthesizer=run_editorial_synthesizer
)

print("✅ Agent router function references configured")

# ═══════════════════════════════════════════════════════════════
# NEWSLETTER SUBSCRIPTION ENDPOINTS
# ═══════════════════════════════════════════════════════════════

# ========== AGENT TRIGGER ENDPOINTS ==========
# These endpoints allow manual triggering of agents from the admin panel

@app.post("/run-scout")
async def trigger_scout_agent():
    """Manually trigger the Scout/News agent"""
    import threading
    threading.Thread(target=run_scout_agent, args=("AI News", "general")).start()
    return {"status": "triggered", "agent": "Scout"}

    return {"status": "triggered", "agent": "Scout"}

@app.post("/run-social-science")
async def trigger_social_science_agent():
    """Manually trigger the Social Science agent"""
    import threading
    threading.Thread(target=run_social_science_agent).start()
    return {"status": "triggered", "agent": "Social Science"}

@app.post("/run-business")
async def trigger_business_agent():
    """Manually trigger the Business agent"""
    import threading
    threading.Thread(target=run_business_agent).start()
    return {"status": "triggered", "agent": "Business"}

@app.post("/run-science")
async def trigger_science_agent():
    """Manually trigger the Science agent"""
    import threading
    threading.Thread(target=run_science_agent).start()
    return {"status": "triggered", "agent": "Science"}

@app.post("/run-chemistry")
async def trigger_chemistry_agent_manual():
    """Manually trigger the Chemistry agent"""
    import threading
    threading.Thread(target=run_chemistry_agent).start()
    return {"status": "triggered", "agent": "Chemistry"}

@app.post("/run-coding")
async def trigger_coding_agent():
    """Manually trigger the Coding agent"""
    import threading
    threading.Thread(target=run_coding_agent).start()
    return {"status": "triggered", "agent": "Coding"}

@app.post("/run-china-ai")
async def trigger_china_ai_agent():
    """Manually trigger the China AI agent"""
    import threading
    threading.Thread(target=run_china_ai_agent).start()
    return {"status": "triggered", "agent": "China AI"}

@app.post("/run-insight")
async def trigger_insight_agent():
    """Manually trigger the Insight agent"""
    import threading
    threading.Thread(target=run_insight_agent).start()
    return {"status": "triggered", "agent": "Insight"}

@app.post("/run-arxiv")
async def trigger_arxiv_agent():
    """Manually trigger the arXiv agent"""
    import threading
    threading.Thread(target=run_arxiv_agent).start()
    return {"status": "triggered", "agent": "arXiv"}

@app.post("/run-north-america")
async def trigger_north_america_agent():
    """Manually trigger the North America Research agent"""
    import threading
    threading.Thread(target=run_north_america_research_agent).start()
    return {"status": "triggered", "agent": "North America Research"}

@app.post("/run-event-assistant")
async def trigger_event_assistant_agent():
    """Manually trigger the Event Assistant agent"""
    import threading
    threading.Thread(target=run_event_assistant).start()
    return {"status": "triggered", "agent": "Event Assistant"}

@app.post("/run-explainer")
async def trigger_explainer_agent():
    """Manually trigger the Explainer agent"""
    import threading
    threading.Thread(target=run_explainer_agent).start()
    return {"status": "triggered", "agent": "Explainer"}

@app.post("/run-editor-assignment")
async def trigger_editor_assignment_agent():
    """Manually trigger the Editor Assignment agent"""
    import threading
    threading.Thread(target=run_editor_assignment).start()
    return {"status": "triggered", "agent": "Editor Assignment"}

@app.post("/run-editorial")
async def trigger_editorial_agent():
    """Manually trigger the Editorial agent"""
    import threading
    threading.Thread(target=run_editorial_agent).start()
    return {"status": "triggered", "agent": "Editorial"}

@app.post("/run-editorial-synthesizer")
async def trigger_editorial_synthesizer():
    """Manually trigger the Editorial Synthesizer agent"""
    import threading
    threading.Thread(target=run_editorial_synthesizer).start()
    return {"status": "triggered", "agent": "Editorial Synthesizer", "note": "This will take 25-40 minutes to complete"}

@app.post("/trigger/medical-ai")
async def trigger_medical_ai():
    """Manually trigger the Medical AI agent"""
    import threading
    threading.Thread(target=run_medical_ai_agent).start()
    return {"status": "triggered", "agent": "Medical AI"}


# ========== NEWSLETTER ENDPOINTS ==========

# Pydantic model for newsletter subscription
class NewsletterSubscribeRequest(BaseModel):
    email: str

@app.get("/api/newsletter/topics")
async def get_newsletter_topics():
    """Get available newsletter topics for subscription"""
    return {
        "topics": [
            {
                "id": "ai_tech",
                "name": "Weekly AI Tech News",
                "name_hu": "Heti AI Tech Hírek",
                "description": "Latest AI models, APIs, frameworks",
                "schedule": "Monday 09:00 UTC"
            },
            {
                "id": "general_ai",
                "name": "Weekly General AI News",
                "name_hu": "Heti Általános AI Hírek",
                "description": "AI in industry, societal impact",
                "schedule": "Wednesday 09:00 UTC"
            },
            {
                "id": "ai_human",
                "name": "Weekly AI & Human Relations",
                "name_hu": "Heti AI és Emberi Kapcsolatok",
                "description": "AI ethics, job market, collaboration",
                "schedule": "Friday 09:00 UTC"
            }
        ]
    }

@app.post("/api/newsletter/subscribe")
async def subscribe_newsletter(request: NewsletterSubscribeRequest, db: Session = Depends(get_db)):
    """Subscribe to the daily AI newsletter with email verification"""
    from email_service import send_verification_email, generate_verification_token
    
    email = request.email.lower().strip()
    try:
        # Check if already subscribed
        existing = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.email == email
        ).first()
        
        if existing:
            if existing.is_active and existing.email_verified:
                return {"status": "already_subscribed", "message": "You're already subscribed!"}
            elif existing.is_active and not existing.email_verified:
                # Resend verification email
                token = generate_verification_token()
                existing.verification_token = token
                existing.verification_sent_at = datetime.now()
                db.commit()
                send_verification_email(email, token)
                return {"status": "verification_sent", "message": "Verification email resent! Check your inbox."}
            else:
                # Reactivate subscription - send new verification
                token = generate_verification_token()
                existing.is_active = 1
                existing.subscribed_at = datetime.now()
                existing.unsubscribed_at = None
                existing.email_verified = 0
                existing.verification_token = token
                existing.verification_sent_at = datetime.now()
                db.commit()
                send_verification_email(email, token)
                return {"status": "verification_sent", "message": "Welcome back! Please verify your email."}
        
        # New subscriber - create with verification token
        token = generate_verification_token()
        subscriber = NewsletterSubscriber(
            email=email,
            email_verified=0,
            verification_token=token,
            verification_sent_at=datetime.now()
        )
        db.add(subscriber)
        db.commit()
        
        # Send verification email
        send_verification_email(email, token)
        
        return {"status": "verification_sent", "message": "Please check your email to verify your subscription!"}
        
    except Exception as e:
        print(f"Newsletter subscription error: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/newsletter/unsubscribe")
async def unsubscribe_newsletter(request: NewsletterSubscribeRequest, db: Session = Depends(get_db)):
    """Unsubscribe from the newsletter"""
    email = request.email
    try:
        subscriber = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.email == email
        ).first()
        
        if not subscriber:
            return {"status": "not_found", "message": "Email not found in our records."}
        
        if not subscriber.is_active:
            return {"status": "already_unsubscribed", "message": "You're already unsubscribed."}
            
        subscriber.is_active = 0
        subscriber.unsubscribed_at = datetime.now()
        db.commit()
        
        return {"status": "unsubscribed", "message": "Successfully unsubscribed. We're sorry to see you go!"}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/newsletter/subscribers/count")
async def get_subscriber_count(db: Session = Depends(get_db)):
    """Get the number of active subscribers (admin endpoint)"""
    count = db.query(NewsletterSubscriber).filter(NewsletterSubscriber.is_active == 1).count()
    return {"active_subscribers": count}

@app.get("/api/newsletter/verify")
async def verify_newsletter_subscription(token: str, db: Session = Depends(get_db)):
    """Verify email subscription via token from email link"""
    from email_service import send_welcome_email
    from fastapi.responses import RedirectResponse
    
    try:
        # Find subscriber by token
        subscriber = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.verification_token == token
        ).first()
        
        if not subscriber:
            # Redirect to error page
            return RedirectResponse(url="/newsletter/settings?error=invalid_token")
        
        if subscriber.email_verified:
            # Already verified
            return RedirectResponse(url="/newsletter/settings?status=already_verified")
        
        # Check if token is expired (24 hours)
        if subscriber.verification_sent_at:
            from datetime import timedelta
            if datetime.now() - subscriber.verification_sent_at > timedelta(hours=24):
                return RedirectResponse(url="/newsletter/settings?error=expired_token")
        
        # Mark as verified
        subscriber.email_verified = 1
        subscriber.verified_at = datetime.now()
        subscriber.gdpr_consent = 1
        subscriber.gdpr_consent_date = datetime.now()
        subscriber.verification_token = None  # Clear token after use
        db.commit()
        
        # Send welcome email
        send_welcome_email(subscriber.email)
        
        # Redirect to success page
        return RedirectResponse(url="/newsletter/settings?status=verified")
        
    except Exception as e:
        print(f"Verification error: {e}")
        return RedirectResponse(url="/newsletter/settings?error=server_error")

# ═══════════════════════════════════════════════════════════════
# HONEYPOT - ADMIN PATH SECURITY
# ═══════════════════════════════════════════════════════════════
# The real admin is now at /mgmt-a5e69139754f5ef38c7598ca2ffd4069
# This catches attackers trying to access the common /admin path

@app.get("/admin")
@app.get("/admin/{path:path}")
@app.post("/admin")
@app.post("/admin/{path:path}")
async def admin_honeypot(request: Request, path: str = ""):
    """
    Honeypot endpoint for /admin path.
    Logs suspicious access attempts and returns 404.
    Real admin panel is at obfuscated path.
    """
    import asyncio
    
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Log the suspicious access attempt
    logger.warning(
        f"HONEYPOT: /admin/{path} accessed",
        extra={
            "component": "security",
            "client_ip": client_ip,
            "user_agent": user_agent,
            "path": f"/admin/{path}",
            "method": request.method
        }
    )
    
    print(f"🍯 HONEYPOT triggered: /admin/{path} from {client_ip}")
    
    # Slow down the response to tarpit potential attackers (2 seconds)
    await asyncio.sleep(2)
    
    # Return 404 to not reveal this is a honeypot
    raise HTTPException(status_code=404, detail="Not Found")
        
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

