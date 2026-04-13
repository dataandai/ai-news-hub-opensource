"""
Rate limiting implementation for FastAPI
Protects against DDoS and brute force attacks
"""
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import time
from collections import defaultdict
from typing import Dict, Tuple
import os

class RateLimiter:
    """In-memory rate limiter (use Redis for production)"""
    
    def __init__(self):
        # Structure: {ip_address: [(timestamp, endpoint), ...]}
        self.requests: Dict[str, list] = defaultdict(list)
        
        # Configurable limits
        self.max_requests_per_minute = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
        self.max_requests_per_hour = int(os.getenv("RATE_LIMIT_PER_HOUR", "1000"))
        
        # Endpoint-specific limits
        self.endpoint_limits = {
            "/api/newsletter/subscribe": (5, 60),  # 5 per minute
            "/api/comments": (10, 60),  # 10 per minute
            "/api/mgmt-a5e69139754f5ef38c7598ca2ffd4069": (30, 60),  # 30 per minute for admin
            "/api/auth/login": (5, 60),  # 5 login attempts per minute per IP
            "/api/auth/2fa": (5, 60),    # 5 2FA attempts per minute
        }
    
    def clean_old_requests(self, ip: str, current_time: float):
        """Remove requests older than 1 hour"""
        if ip in self.requests:
            self.requests[ip] = [
                (ts, endpoint) for ts, endpoint in self.requests[ip]
                if current_time - ts < 3600  # 1 hour
            ]
    
    def is_rate_limited(self, ip: str, endpoint: str) -> Tuple[bool, str]:
        """
        Check if request should be rate limited
        Returns: (is_limited, reason)
        """
        current_time = time.time()
        
        # Clean old requests
        self.clean_old_requests(ip, current_time)
        
        # Check endpoint-specific limits
        for pattern, (limit, window) in self.endpoint_limits.items():
            if endpoint.startswith(pattern):
                recent_requests = [
                    ts for ts, ep in self.requests[ip]
                    if ep.startswith(pattern) and current_time - ts < window
                ]
                if len(recent_requests) >= limit:
                    return True, f"Rate limit exceeded: {limit} requests per {window}s for {pattern}"
        
        # Check per-minute limit
        minute_ago = current_time - 60
        requests_last_minute = sum(
            1 for ts, _ in self.requests[ip]
            if ts > minute_ago
        )
        
        if requests_last_minute >= self.max_requests_per_minute:
            return True, f"Rate limit exceeded: {self.max_requests_per_minute} requests per minute"
        
        # Check per-hour limit
        hour_ago = current_time - 3600
        requests_last_hour = sum(
            1 for ts, _ in self.requests[ip]
            if ts > hour_ago
        )
        
        if requests_last_hour >= self.max_requests_per_hour:
            return True, f"Rate limit exceeded: {self.max_requests_per_hour} requests per hour"
        
        # Add current request
        self.requests[ip].append((current_time, endpoint))
        
        return False, ""
    
    def get_remaining_quota(self, ip: str) -> Dict[str, int]:
        """Get remaining request quota for an IP"""
        current_time = time.time()
        self.clean_old_requests(ip, current_time)
        
        minute_ago = current_time - 60
        hour_ago = current_time - 3600
        
        requests_last_minute = sum(1 for ts, _ in self.requests[ip] if ts > minute_ago)
        requests_last_hour = sum(1 for ts, _ in self.requests[ip] if ts > hour_ago)
        
        return {
            "remaining_minute": max(0, self.max_requests_per_minute - requests_last_minute),
            "remaining_hour": max(0, self.max_requests_per_hour - requests_last_hour),
            "total_minute": self.max_requests_per_minute,
            "total_hour": self.max_requests_per_hour,
        }

# Global rate limiter instance
rate_limiter = RateLimiter()

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to enforce rate limiting (Redis-backed with memory fallback)"""
    
    def __init__(self, app, limiter = None):
        super().__init__(app)
        # Try to use Redis rate limiter, fall back to in-memory
        try:
            from redis_rate_limiter import redis_rate_limiter
            self.limiter = redis_rate_limiter
            self.use_redis = True
        except ImportError:
            self.limiter = limiter or rate_limiter
            self.use_redis = False
    
    def is_internal_ip(self, ip: str) -> bool:
        """Check if IP is internal/trusted"""
        if ip in ["127.0.0.1", "localhost"]:
            return True
        # Check Docker network range
        if ip.startswith("172.18.") or ip.startswith("172.17.") or ip.startswith("172.19."):
            return True
        return False
    
    async def dispatch(self, request: Request, call_next):
        # Get real client IP from X-Forwarded-For header (set by nginx)
        forwarded_for = request.headers.get("X-Forwarded-For", "")
        if forwarded_for:
            # First IP in the list is the real client
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"
        
        # Skip rate limiting for health checks and internal IPs
        if request.url.path in ["/health", "/healthz", "/"]:
            return await call_next(request)
        
        if self.is_internal_ip(client_ip):
            return await call_next(request)
        
        # Check if IP is blocked (Redis only)
        if self.use_redis:
            is_blocked, block_reason = self.limiter.is_blocked(client_ip)
            if is_blocked:
                print(f"🚫 Blocked IP attempted access: {client_ip} - {block_reason}")
                return JSONResponse(
                    status_code=403,
                    content={
                        "error": "Forbidden",
                        "message": "Your IP has been blocked due to suspicious activity"
                    }
                )
        
        # Check rate limit (with tier support for future subscriber handling)
        is_limited, reason = self.limiter.is_rate_limited(client_ip, request.url.path)
        
        if is_limited:
            # Log security event
            print(f"⚠️ SECURITY: Rate limit blocked {client_ip} - {reason} - Path: {request.url.path}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too Many Requests",
                    "message": reason,
                    "retry_after": 60
                },
                headers={"Retry-After": "60"}
            )
        
        # Add rate limit headers to response
        response = await call_next(request)
        quota = self.limiter.get_remaining_quota(client_ip)
        
        response.headers["X-RateLimit-Limit-Minute"] = str(quota["total_minute"])
        response.headers["X-RateLimit-Remaining-Minute"] = str(quota["remaining_minute"])
        response.headers["X-RateLimit-Limit-Hour"] = str(quota["total_hour"])
        response.headers["X-RateLimit-Remaining-Hour"] = str(quota["remaining_hour"])
        
        return response

def setup_rate_limiting(app):
    """Setup rate limiting middleware with Redis support"""
    app.add_middleware(RateLimitMiddleware)
    print("✅ Rate limiting middleware enabled")

