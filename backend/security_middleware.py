"""
Security middleware for FastAPI application
Implements CORS, security headers, and request validation
"""
from fastapi import Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import os
from typing import List

def get_cors_origins() -> List[str]:
    """Get allowed CORS origins from environment or use defaults"""
    origins_env = os.getenv("CORS_ORIGINS", "")
    if origins_env:
        return [origin.strip() for origin in origins_env.split(",")]
    
    # Production + development origins
    return [
        "https://theainewshub.com",
        "https://www.theainewshub.com",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
    ]

def setup_cors(app):
    """Configure CORS middleware with production-ready settings"""
    environment = os.getenv("ENVIRONMENT", "development")
    allowed_origins = get_cors_origins()
    
    # In production, use explicit origins; in development, allow all
    if environment == "production":
        app.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
            max_age=3600,
        )
        print(f"✅ CORS configured for production: {allowed_origins}")
    else:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
            max_age=3600,
        )
        print("⚠️ CORS: Development mode, allowing all origins")

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Strict-Transport-Security (HSTS)
        # Forces HTTPS for 1 year, including subdomains
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # X-Content-Type-Options
        # Prevents MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # X-Frame-Options
        # Prevents clickjacking attacks
        response.headers["X-Frame-Options"] = "DENY"
        
        # X-XSS-Protection
        # Enable XSS filter in older browsers
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Content-Security-Policy (CSP)
        # Restrict resource loading to prevent XSS
        csp_policy = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self' http://localhost:* ws://localhost:*; "
            "frame-ancestors 'none';"
        )
        response.headers["Content-Security-Policy"] = csp_policy
        
        # Referrer-Policy
        # Control referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Permissions-Policy (formerly Feature-Policy)
        # Disable unnecessary browser features
        response.headers["Permissions-Policy"] = (
            "geolocation=(), "
            "microphone=(), "
            "camera=(), "
            "payment=(), "
            "usb=()"
        )
        
        # Remove server identification
        # Remove server identification
        if "Server" in response.headers:
            del response.headers["Server"]
        
        return response

class RequestValidationMiddleware(BaseHTTPMiddleware):
    """Validate and sanitize incoming requests"""
    
    async def dispatch(self, request: Request, call_next):
        # Block suspicious user agents
        user_agent = request.headers.get("user-agent", "").lower()
        suspicious_agents = ["sqlmap", "nikto", "scanner", "bot", "crawler"]
        
        if any(agent in user_agent for agent in suspicious_agents):
            # Log suspicious request
            print(f"⚠️ Blocked suspicious user agent: {user_agent}")
            raise HTTPException(status_code=403, detail="Forbidden")
        
        # Block excessively large requests (10MB limit)
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > 10 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Request too large")
        
        # Validate Content-Type for POST/PUT requests
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")
            allowed_types = ["application/json", "multipart/form-data", "application/x-www-form-urlencoded"]
            
            if not any(allowed_type in content_type for allowed_type in allowed_types):
                raise HTTPException(status_code=415, detail="Unsupported Media Type")
        
        return await call_next(request)

def setup_security_middleware(app):
    """Setup all security middleware - Military Grade 🛡️"""
    environment = os.getenv("ENVIRONMENT", "development")
    
    # Order matters: CORS first, then security headers, then validation
    setup_cors(app)
    
    # Enable security headers (safe for all environments)
    app.add_middleware(SecurityHeadersMiddleware)
    print("✅ Security headers middleware enabled")
    
    # Enable request validation in production
    if environment == "production":
        app.add_middleware(RequestValidationMiddleware)
        print("✅ Request validation middleware enabled (production)")
    else:
        print("⚠️ Request validation disabled (development mode)")
