"""
Rate Limiter for Gemini API calls
Ensures we don't exceed 15 API calls per minute
"""
import time
import random
import logging
from threading import Lock
from collections import deque

logger = logging.getLogger(__name__)

class RateLimiter:
    def __init__(self, max_calls: int = 15, time_window: int = 60):
        """
        Args:
            max_calls: Maximum number of calls allowed in the time window
            time_window: Time window in seconds (default 60 = 1 minute)
        """
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = deque()
        self.lock = Lock()
    
    def wait_if_needed(self):
        """
        Wait if necessary to respect rate limits.
        Blocks until a call can be made safely.
        """
        with self.lock:
            now = time.time()
            
            # Remove calls outside the time window
            while self.calls and self.calls[0] < now - self.time_window:
                self.calls.popleft()
            
            # If we're at the limit, wait until the oldest call expires
            if len(self.calls) >= self.max_calls:
                sleep_time = self.calls[0] + self.time_window - now + 0.1  # Add 100ms buffer
                if sleep_time > 0:
                    logger.info(f"Rate limit reached. Waiting {sleep_time:.1f}s before next API call...")
                    time.sleep(sleep_time)
                    # Clean up expired calls again
                    now = time.time()
                    while self.calls and self.calls[0] < now - self.time_window:
                        self.calls.popleft()
            
            # Record this call
            self.calls.append(time.time())
            logger.debug(f"API call allowed. Current count: {len(self.calls)}/{self.max_calls} in last minute")
    
    def get_current_count(self) -> int:
        """Get current number of calls in the time window"""
        with self.lock:
            now = time.time()
            while self.calls and self.calls[0] < now - self.time_window:
                self.calls.popleft()
            return len(self.calls)

# Global rate limiter instance
gemini_rate_limiter = RateLimiter(max_calls=15, time_window=60)

def call_with_retry(func, *args, **kwargs):
    """
    Executes a function with exponential backoff for 429 errors.
    """
    max_retries = 5
    base_delay = 2
    
    for attempt in range(max_retries):
        try:
            # Respect the rate limiter first
            gemini_rate_limiter.wait_if_needed()
            
            return func(*args, **kwargs)
            
        except Exception as e:
            error_str = str(e).lower()
            # Check for 429 or resource exhausted errors
            if "429" in error_str or "resource exhausted" in error_str or "quota" in error_str:
                if attempt == max_retries - 1:
                    logger.error(f"Max retries reached for API call. Error: {e}")
                    raise e
                
                # Exponential backoff with jitter
                delay = (base_delay * (2 ** attempt)) + (random.random() * 1)
                logger.warning(f"API Rate Limit (429). Retrying in {delay:.1f}s (Attempt {attempt + 1}/{max_retries})...")
                time.sleep(delay)
            else:
                # Re-raise other errors immediately
                raise e
