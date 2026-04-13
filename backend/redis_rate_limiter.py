"""
Redis-backed Rate Limiting for Production
Persistent, distributed rate limiting that survives container restarts.
Falls back to in-memory if Redis is unavailable.
"""
import os
import time
import asyncio
from typing import Dict, Tuple, Optional
from collections import defaultdict

# Try to import redis, fall back gracefully
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None


class RedisRateLimiter:
    """
    Production-grade Redis-backed rate limiter.
    
    Features:
    - Persistent across container restarts
    - Distributed across multiple backend instances
    - Automatic fallback to in-memory if Redis unavailable
    - Configurable per-endpoint limits
    - Subscription tier support (prepared for Phase 1)
    """
    
    def __init__(self):
        self.redis_url = os.getenv("REDIS_URL", "redis://redis:6379")
        self._redis_client: Optional[redis.Redis] = None
        self._redis_connected = False
        
        # Fallback in-memory storage
        self._memory_requests: Dict[str, list] = defaultdict(list)
        
        # Configurable limits
        self.max_requests_per_minute = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))
        self.max_requests_per_hour = int(os.getenv("RATE_LIMIT_PER_HOUR", "2000"))
        
        # Endpoint-specific limits (stricter for sensitive endpoints)
        self.endpoint_limits = {
            "/api/auth/login": (5, 60),           # 5 per minute (brute force protection)
            "/api/auth/2fa": (5, 60),             # 5 per minute
            "/api/newsletter/subscribe": (5, 60), # 5 per minute (spam protection)
            "/api/comments": (10, 60),            # 10 per minute
            "/api/mgmt-a5e69139754f5ef38c7598ca2ffd4069": (30, 60),               # 30 per minute
            "/run-editorial-synthesizer": (2, 3600),  # 2 per hour (expensive operation)
        }
        
        # Subscription tier limits (for future use)
        self.tier_limits = {
            "free": {"per_minute": 30, "per_hour": 500},
            "basic": {"per_minute": 100, "per_hour": 2000},
            "pro": {"per_minute": 500, "per_hour": 10000},
            "enterprise": {"per_minute": 2000, "per_hour": 50000},
        }
        
        # Try to connect to Redis
        self._connect_redis()
    
    def _connect_redis(self):
        """Attempt to connect to Redis"""
        if not REDIS_AVAILABLE:
            print("⚠️ Redis package not installed, using in-memory rate limiting")
            return
        
        try:
            self._redis_client = redis.from_url(
                self.redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2
            )
            # Test connection
            self._redis_client.ping()
            self._redis_connected = True
            print("✅ Redis rate limiter connected")
        except Exception as e:
            print(f"⚠️ Redis connection failed: {e}, using in-memory fallback")
            self._redis_connected = False
    
    def _get_redis_key(self, ip: str, window: str) -> str:
        """Generate Redis key for rate limiting"""
        return f"ratelimit:{ip}:{window}"
    
    def is_rate_limited(self, ip: str, endpoint: str, tier: str = "free") -> Tuple[bool, str]:
        """
        Check if request should be rate limited.
        Returns: (is_limited, reason)
        """
        # Check endpoint-specific limits first
        for pattern, (limit, window) in self.endpoint_limits.items():
            if endpoint.startswith(pattern):
                is_limited, reason = self._check_limit(ip, pattern, limit, window)
                if is_limited:
                    return True, reason
        
        # Check general tier-based limits
        tier_config = self.tier_limits.get(tier, self.tier_limits["free"])
        
        # Per-minute check
        is_limited, reason = self._check_limit(
            ip, "global:minute", 
            tier_config["per_minute"], 60
        )
        if is_limited:
            return True, reason
        
        # Per-hour check
        is_limited, reason = self._check_limit(
            ip, "global:hour",
            tier_config["per_hour"], 3600
        )
        if is_limited:
            return True, reason
        
        return False, ""
    
    def _check_limit(self, ip: str, scope: str, limit: int, window_seconds: int) -> Tuple[bool, str]:
        """Check rate limit using Redis or memory fallback"""
        if self._redis_connected and self._redis_client:
            return self._check_limit_redis(ip, scope, limit, window_seconds)
        else:
            return self._check_limit_memory(ip, scope, limit, window_seconds)
    
    def _check_limit_redis(self, ip: str, scope: str, limit: int, window_seconds: int) -> Tuple[bool, str]:
        """Check rate limit using Redis sliding window"""
        try:
            key = f"ratelimit:{ip}:{scope}"
            current_time = int(time.time())
            window_start = current_time - window_seconds
            
            pipe = self._redis_client.pipeline()
            
            # Remove old entries outside the window
            pipe.zremrangebyscore(key, 0, window_start)
            
            # Count current requests in window
            pipe.zcard(key)
            
            # Add current request
            pipe.zadd(key, {str(current_time): current_time})
            
            # Set expiry on the key
            pipe.expire(key, window_seconds + 60)
            
            results = pipe.execute()
            current_count = results[1]  # zcard result
            
            if current_count >= limit:
                return True, f"Rate limit exceeded: {limit} requests per {window_seconds}s for {scope}"
            
            return False, ""
            
        except Exception as e:
            print(f"⚠️ Redis error: {e}, falling back to memory")
            self._redis_connected = False
            return self._check_limit_memory(ip, scope, limit, window_seconds)
    
    def _check_limit_memory(self, ip: str, scope: str, limit: int, window_seconds: int) -> Tuple[bool, str]:
        """Fallback in-memory rate limiting"""
        current_time = time.time()
        key = f"{ip}:{scope}"
        
        # Clean old entries
        self._memory_requests[key] = [
            ts for ts in self._memory_requests[key]
            if current_time - ts < window_seconds
        ]
        
        # Check limit
        if len(self._memory_requests[key]) >= limit:
            return True, f"Rate limit exceeded: {limit} requests per {window_seconds}s for {scope}"
        
        # Add current request
        self._memory_requests[key].append(current_time)
        
        return False, ""
    
    def get_remaining_quota(self, ip: str, tier: str = "free") -> Dict[str, int]:
        """Get remaining request quota for an IP"""
        tier_config = self.tier_limits.get(tier, self.tier_limits["free"])
        
        if self._redis_connected and self._redis_client:
            try:
                minute_key = f"ratelimit:{ip}:global:minute"
                hour_key = f"ratelimit:{ip}:global:hour"
                
                current_time = int(time.time())
                
                # Get counts from Redis
                minute_count = self._redis_client.zcount(minute_key, current_time - 60, current_time)
                hour_count = self._redis_client.zcount(hour_key, current_time - 3600, current_time)
                
                return {
                    "remaining_minute": max(0, tier_config["per_minute"] - minute_count),
                    "remaining_hour": max(0, tier_config["per_hour"] - hour_count),
                    "total_minute": tier_config["per_minute"],
                    "total_hour": tier_config["per_hour"],
                    "tier": tier
                }
            except Exception:
                pass
        
        # Fallback
        return {
            "remaining_minute": tier_config["per_minute"],
            "remaining_hour": tier_config["per_hour"],
            "total_minute": tier_config["per_minute"],
            "total_hour": tier_config["per_hour"],
            "tier": tier
        }
    
    def block_ip(self, ip: str, duration_seconds: int = 3600, reason: str = "suspicious activity"):
        """Manually block an IP address"""
        if self._redis_connected and self._redis_client:
            try:
                key = f"blocked:{ip}"
                self._redis_client.setex(key, duration_seconds, reason)
                print(f"🚫 Blocked IP {ip} for {duration_seconds}s: {reason}")
                return True
            except Exception as e:
                print(f"Failed to block IP: {e}")
        return False
    
    def is_blocked(self, ip: str) -> Tuple[bool, str]:
        """Check if IP is blocked"""
        if self._redis_connected and self._redis_client:
            try:
                key = f"blocked:{ip}"
                reason = self._redis_client.get(key)
                if reason:
                    return True, reason
            except Exception:
                pass
        return False, ""


# Global instance
redis_rate_limiter = RedisRateLimiter()
