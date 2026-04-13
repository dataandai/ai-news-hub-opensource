"""
Input validation and sanitization utilities
Protects against XSS, SQL injection, and other injection attacks
"""
from pydantic import BaseModel, validator, EmailStr, constr
from typing import Optional
import re
import html
import bleach

# Allowed HTML tags and attributes for user content (very restrictive)
ALLOWED_TAGS = ['p', 'br', 'strong', 'em', 'u', 'a', 'ul', 'ol', 'li']
ALLOWED_ATTRIBUTES = {'a': ['href', 'title']}
ALLOWED_PROTOCOLS = ['http', 'https']

def sanitize_html(text: str) -> str:
    """
    Sanitize HTML input to prevent XSS attacks
    Removes all HTML except whitelisted tags and attributes
    """
    if not text:
        return ""
    
    # Use bleach to clean HTML
    cleaned = bleach.clean(
        text,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True
    )
    
    return cleaned

def sanitize_plain_text(text: str) -> str:
    """
    Sanitize plain text by escaping HTML entities
    """
    if not text:
        return ""
    
    return html.escape(text).strip()

def validate_url(url: str) -> bool:
    """
    Validate URL format and protocol
    """
    if not url:
        return False
    
    # URL regex pattern
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    
    return bool(url_pattern.match(url))

def detect_sql_injection(text: str) -> bool:
    """
    Detect potential SQL injection patterns
    Returns True if suspicious patterns found
    """
    if not text:
        return False
    
    # Common SQL injection patterns
    sql_patterns = [
        r"('|(\\'))",  # SQL strings
        r"(--|\#|\/\*)",  # SQL comments
        r"(\bunion\b|\bselect\b|\binsert\b|\bupdate\b|\bdelete\b|\bdrop\b)",  # SQL keywords
        r"(\bor\b\s+\d+\s*=\s*\d+)",  # OR 1=1 patterns
        r"(;.*drop|;.*delete|;.*insert)",  # Chained SQL commands
    ]
    
    text_lower = text.lower()
    for pattern in sql_patterns:
        if re.search(pattern, text_lower):
            return True
    
    return False

def detect_xss(text: str) -> bool:
    """
    Detect potential XSS attack patterns
    Returns True if suspicious patterns found
    """
    if not text:
        return False
    
    # Common XSS patterns
    xss_patterns = [
        r"<script[^>]*>.*?</script>",  # Script tags
        r"javascript:",  # Javascript protocol
        r"on\w+\s*=",  # Event handlers (onclick, onerror, etc.)
        r"<iframe",  # Iframe injection
        r"<object",  # Object injection
        r"<embed",  # Embed injection
    ]
    
    text_lower = text.lower()
    for pattern in xss_patterns:
        if re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL):
            return True
    
    return False

# Pydantic models with validation

class SafeEmailInput(BaseModel):
    """Email input with validation"""
    email: EmailStr
    
    @validator('email')
    def validate_email(cls, v):
        if not v or '@' not in v:
            raise ValueError('Invalid email format')
        return v.lower().strip()

class SafeTextInput(BaseModel):
    """Short text input (e.g., titles, names)"""
    text: constr(min_length=1, max_length=200, strip_whitespace=True)
    
    @validator('text')
    def sanitize_and_validate(cls, v):
        if detect_xss(v):
            raise ValueError('Potential XSS attack detected')
        if detect_sql_injection(v):
            raise ValueError('Potential SQL injection detected')
        return sanitize_plain_text(v)

class SafeContentInput(BaseModel):
    """Long text content with HTML (e.g., comments, articles)"""
    content: constr(min_length=1, max_length=10000, strip_whitespace=True)
    
    @validator('content')
    def sanitize_and_validate(cls, v):
        if detect_sql_injection(v):
            raise ValueError('Potential SQL injection detected')
        return sanitize_html(v)

class SafeURLInput(BaseModel):
    """URL input with validation"""
    url: constr(max_length=2048, strip_whitespace=True)
    
    @validator('url')
    def validate_url_format(cls, v):
        if not validate_url(v):
            raise ValueError('Invalid URL format')
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must use HTTP or HTTPS protocol')
        return v

class SafeCommentInput(BaseModel):
    """Comment submission with full validation"""
    author_name: constr(min_length=1, max_length=100, strip_whitespace=True)
    author_email: EmailStr
    content: constr(min_length=1, max_length=5000, strip_whitespace=True)
    article_id: int
    
    @validator('author_name')
    def sanitize_name(cls, v):
        if detect_xss(v) or detect_sql_injection(v):
            raise ValueError('Invalid characters in name')
        return sanitize_plain_text(v)
    
    @validator('content')
    def sanitize_content(cls, v):
        if detect_sql_injection(v):
            raise ValueError('Potent ial SQL injection detected')
        return sanitize_html(v)
    
    @validator('article_id')
    def validate_article_id(cls, v):
        if v < 1:
            raise ValueError('Invalid article ID')
        return v

class SafeNewsletterInput(BaseModel):
    """Newsletter subscription with validation"""
    email: EmailStr
    
    @validator('email')
    def validate_and_sanitize(cls, v):
        # Additional checks
        if len(v) > 254:  # RFC 5321
            raise ValueError('Email too long')
        
        # Check for common disposable email domains
        disposable_domains = ['tempmail.com', 'throwaway.email', '10minutemail.com']
        domain = v.split('@')[1].lower()
        if domain in disposable_domains:
            raise ValueError('Disposable email addresses not allowed')
        
        return v.lower().strip()

# Validation utilities

def validate_pagination(page: int = 1, page_size: int = 10) -> tuple:
    """
    Validate and sanitize pagination parameters
    Returns (safe_page, safe_page_size)
    """
    safe_page = max(1, min(page, 1000))  # Max 1000 pages
    safe_page_size = max(1, min(page_size, 100))  # Max 100 items per page
    
    return safe_page, safe_page_size

def validate_sort_order(sort_by: str, allowed_fields: list) -> str:
    """
    Validate sort field to prevent SQL injection
    """
    if sort_by not in allowed_fields:
        return allowed_fields[0]  # Default to first allowed field
    return sort_by
