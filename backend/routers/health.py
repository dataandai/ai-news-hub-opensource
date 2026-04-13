"""
Health Check and Metrics Router

Handles health checks, root endpoint, and optional Prometheus metrics.
"""

from fastapi import APIRouter
from database import get_db, Article
from sqlalchemy import func
from datetime import datetime

router = APIRouter()


@router.get("/", tags=["Health"])
async def root():
    """Root endpoint - health check"""
    return {
        "status": "online",
        "service": "AI News Portal API",
        "version": "1.0.0",
        "message": "Welcome to the AI News Portal API"
    }


@router.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check with component status"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {}
    }
    
    # Check database
    try:
        db_session = next(get_db())
        db_session.execute(func.now())
        health_status["components"]["database"] = "healthy"
        db_session.close()
    except Exception as e:
        health_status["components"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check vector DB
    try:
        from vector_db import get_vector_db
        vector_db = get_vector_db()
        if vector_db:
            health_status["components"]["vector_db"] = "healthy"
        else:
            health_status["components"]["vector_db"] = "not configured"
    except Exception as e:
        health_status["components"]["vector_db"] = f"unhealthy: {str(e)}"
    
    return health_status


# Optional: Prometheus metrics endpoint
# This will be populated if Prometheus monitoring is enabled in main.py
