"""
Health check and monitoring endpoints
Provides system status, database connectivity, and service health
"""
from fastapi import APIRouter, status, Response
from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime
try:
    import psutil
except ImportError:
    psutil = None

import time
import os

# Import database and vector DB
from database import SessionLocal
from vector_db import get_vector_db

router = APIRouter(tags=["Health & Monitoring"])

class HealthStatus(BaseModel):
    """Health check response model"""
    status: str  # "healthy", "degraded", "unhealthy"
    timestamp: datetime
    version: str
    uptime_seconds: float
    checks: Dict[str, dict]

class SystemMetrics(BaseModel):
    """System metrics model"""
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    active_connections: int

# Track startup time
startup_time = time.time()
VERSION = "1.0.0"

def check_database() -> dict:
    """Check PostgreSQL database connectivity"""
    try:
        db = SessionLocal()
        # Try a simple query
        db.execute("SELECT 1")
        db.close()
        
        return {
            "status": "healthy",
            "message": "Database connection successful",
            "response_time_ms": 0  # Could measure actual time
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Database connection failed: {str(e)}",
            "error": str(type(e).__name__)
        }

def check_vector_db() -> dict:
    """Check Qdrant vector database connectivity"""
    try:
        vdb = get_vector_db()
        if vdb is None:
            return {
                "status": "degraded",
                "message": "Vector DB not initialized"
            }
        
        # Try to get collections
        vdb.client.get_collections()
        
        return {
            "status": "healthy",
            "message": "Vector DB connection successful"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Vector DB connection failed: {str(e)}",
            "error": str(type(e).__name__)
        }

def check_disk_space() -> dict:
    """Check available disk space"""
    if psutil is None:
        return {
            "status": "unknown",
            "message": "psutil not installed"
        }
    try:
        disk = psutil.disk_usage('/')
        percent_used = disk.percent
        
        if percent_used > 90:
            status = "unhealthy"
            message = f"Disk space critical: {percent_used}% used"
        elif percent_used > 75:
            status = "degraded"
            message = f"Disk space warning: {percent_used}% used"
        else:
            status = "healthy"
            message = f"Disk space OK: {percent_used}% used"
        
        return {
            "status": status,
            "message": message,
            "percent_used": percent_used,
            "free_gb": disk.free / (1024**3)
        }
    except Exception as e:
        return {
            "status": "unknown",
            "message": f"Could not check disk space: {str(e)}"
        }

def check_memory() -> dict:
    """Check memory usage"""
    if psutil is None:
        return {
            "status": "unknown",
            "message": "psutil not installed"
        }
    try:
        memory = psutil.virtual_memory()
        percent_used = memory.percent
        
        if percent_used > 90:
            status = "unhealthy"
            message = f"Memory critical: {percent_used}% used"
        elif percent_used > 75:
            status = "degraded"
            message = f"Memory warning: {percent_used}% used"
        else:
            status = "healthy"
            message = f"Memory OK: {percent_used}% used"
        
        return {
            "status": status,
            "message": message,
            "percent_used": percent_used,
            "available_gb": memory.available / (1024**3)
        }
    except Exception as e:
        return {
            "status": "unknown",
            "message": f"Could not check memory: {str(e)}"
        }

def check_api_key() -> dict:
    """Check if required API keys are configured"""
    google_api_key = os.getenv("GOOGLE_API_KEY")
    
    if not google_api_key or google_api_key == "your_gemini_api_key_here":
        return {
            "status": "degraded",
            "message": "Google API key not configured or using default value"
        }
    
    return {
        "status": "healthy",
        "message": "API keys configured"
    }

def get_system_metrics() -> SystemMetrics:
    """Get current system metrics"""
    if psutil is None:
        return SystemMetrics(
            cpu_percent=0.0,
            memory_percent=0.0,
            disk_percent=0.0,
            active_connections=0
        )
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Count active network connections (approximation)
        try:
            connections = len(psutil.net_connections())
        except:
            connections = 0
        
        return SystemMetrics(
            cpu_percent=cpu_percent,
            memory_percent=memory.percent,
            disk_percent=disk.percent,
            active_connections=connections
        )
    except Exception as e:
        # Return zeros if we can't get metrics
        return SystemMetrics(
            cpu_percent=0.0,
            memory_percent=0.0,
            disk_percent=0.0,
            active_connections=0
        )

@router.get("/health", response_model=HealthStatus, status_code=status.HTTP_200_OK)
async def health_check(response: Response):
    """
    Comprehensive health check endpoint
    Returns overall system health status
    """
    uptime = time.time() - startup_time
    
    # Run all checks
    checks = {
        "database": check_database(),
        "vector_db": check_vector_db(),
        "disk": check_disk_space(),
        "memory": check_memory(),
        "api_keys": check_api_key()
    }
    
    # Determine overall status
    check_statuses = [check["status"] for check in checks.values()]
    
    if "unhealthy" in check_statuses:
        overall_status = "unhealthy"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    elif "degraded" in check_statuses:
        overall_status = "degraded"
        response.status_code = status.HTTP_200_OK
    else:
        overall_status = "healthy"
        response.status_code = status.HTTP_200_OK
    
    return HealthStatus(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=VERSION,
        uptime_seconds=uptime,
        checks=checks
    )

@router.get("/healthz", status_code=status.HTTP_200_OK)
async def simple_health():
    """
    Simple health check (for load balancers/Docker)
    Returns 200 OK if service is running
    """
    return {"status": "ok"}

@router.get("/metrics", response_model=SystemMetrics)
async def system_metrics():
    """
    Get current system metrics
    Useful for Prometheus/Grafana monitoring
    """
    return get_system_metrics()

@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check(response: Response):
    """
    Readiness check for Kubernetes
    Returns 200 if service can accept traffic
    """
    # Check critical dependencies
    db_check = check_database()
    
    if db_check["status"] == "unhealthy":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "ready": False,
            "reason": "Database not available"
        }
    
    return {
        "ready": True,
        "message": "Service is ready to accept traffic"
    }

@router.get("/live", status_code=status.HTTP_200_OK)
async def liveness_check():
    """
    Liveness check for Kubernetes
    Returns 200 if service is alive (even if not ready)
    """
    return {
        "alive": True,
        "timestamp": datetime.utcnow()
    }

def setup_health_routes(app):
    """Add health check routes to FastAPI app"""
    app.include_router(router)
