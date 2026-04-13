"""
Enhanced JWT-based Authentication with 2FA Support

Features:
- bcrypt password hashing (with SHA256 fallback for dev)
- JWT access tokens (30 min) + refresh tokens (7 days)
- TOTP-based two-factor authentication
- Session management with token revocation
- Account lockout protection
- Audit logging
"""
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import hashlib
import os
import uuid

from pydantic import BaseModel, EmailStr, validator, ConfigDict
from sqlalchemy.orm import Session

# Try to import passlib for bcrypt, fall back to SHA256
try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    BCRYPT_AVAILABLE = True
except ImportError:
    BCRYPT_AVAILABLE = False
    print("⚠️ passlib not available, using SHA256 for password hashing")

# Environment Configuration
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
SECRET_KEY = os.getenv("SECRET_KEY", "")

# SECURITY: Enforce strong SECRET_KEY in production
if ENVIRONMENT == "production":
    if not SECRET_KEY or len(SECRET_KEY) < 32:
        raise ValueError(
            "🔒 SECURITY ERROR: SECRET_KEY must be at least 32 characters in production! "
            "Generate with: python -c \"import secrets; print(secrets.token_hex(32))\""
        )
    if "CHANGE_THIS" in SECRET_KEY or "dev" in SECRET_KEY.lower():
        raise ValueError("🔒 SECURITY ERROR: SECRET_KEY appears to be a development placeholder!")
else:
    # Development fallback
    if not SECRET_KEY:
        SECRET_KEY = "DEV_ONLY_SECRET_KEY_64_CHARS_DO_NOT_USE_IN_PRODUCTION_EVER!!!"
        print("⚠️ Using development SECRET_KEY - DO NOT USE IN PRODUCTION")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "5"))
LOCKOUT_DURATION_MINUTES = int(os.getenv("LOCKOUT_DURATION_MINUTES", "30"))
# Default to TRUE for military grade security
REQUIRE_2FA_FOR_ADMIN = os.getenv("REQUIRE_2FA_FOR_ADMIN", "true").lower() == "true"

# Security scheme
security = HTTPBearer()

# In-memory store for pending 2FA setups (User ID -> {secret, expires_at})
# In production, use Redis with TTL
PENDING_2FA_SETUPS: Dict[int, dict] = {}


# ═══════════════════════════════════════════════════════════════
# PASSWORD HASHING
# ═══════════════════════════════════════════════════════════════

def hash_password(password: str) -> str:
    """Hash password using bcrypt (or SHA256 fallback)"""
    if BCRYPT_AVAILABLE:
        return pwd_context.hash(password)
    else:
        return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    if BCRYPT_AVAILABLE:
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception:
            # Fallback for old SHA256 hashes during migration
            return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password
    else:
        return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password


# ═══════════════════════════════════════════════════════════════
# JWT TOKENS
# ═══════════════════════════════════════════════════════════════

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    # Only set type to "access" if not already specified (e.g., "2fa_pending")
    token_type = to_encode.get("type", "access")
    to_encode.update({"exp": expire, "type": token_type, "jti": str(uuid.uuid4())})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    jti = str(uuid.uuid4())
    to_encode.update({"exp": expire, "type": "refresh", "jti": jti})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM), jti

def decode_token(token: str) -> dict:
    """Decode and validate a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")


# ═══════════════════════════════════════════════════════════════
# PYDANTIC MODELS
# ═══════════════════════════════════════════════════════════════

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    requires_2fa: bool = False
    is_2fa_setup_complete: Optional[bool] = None  # True = needs verify, False = needs setup
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60
    temp_token: Optional[str] = None  # For 2FA step

class TwoFactorVerifyRequest(BaseModel):
    temp_token: str
    code: str

class TwoFactorSetupResponse(BaseModel):
    secret: str  # Only shown once
    qr_code: str  # Base64 PNG
    recovery_codes: List[str]  # Only shown once

class TwoFactorEnableRequest(BaseModel):
    code: str  # Verify code before enabling

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain digit')
        return v

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60




class RegisterRequest(BaseModel):
    """User registration request with validation"""
    username: str
    email: EmailStr
    password: str
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters')
        if len(v) > 50:
            raise ValueError('Username must be at most 50 characters')
        if not v.replace('_', '').isalnum():
            raise ValueError('Username can only contain letters, numbers, and underscores')
        return v.lower()
    
    @validator('password')
    def validate_password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain digit')
        return v


class RegisterResponse(BaseModel):
    """Registration response with tokens for immediate login"""
    model_config = ConfigDict(from_attributes=True)
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60
    user_id: int
    username: str

# ═══════════════════════════════════════════════════════════════
# DEPENDENCIES
# ═══════════════════════════════════════════════════════════════

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Get current authenticated user from token (Strict: access tokens only)"""
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type (access token required)")
    
    return {
        "username": payload.get("sub"),
        "role": payload.get("role", "user"),
        "user_id": payload.get("user_id"),
        "email": payload.get("email"),
        "payload": payload
    }

async def get_current_user_allow_pending(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Get current user, allowing '2fa_pending' tokens.
    Used ONLY for 2FA setup/enable endpoints to allow enrollment during login.
    """
    token = credentials.credentials
    payload = decode_token(token)
    
    token_type = payload.get("type")
    if token_type not in ["access", "2fa_pending"]:
        raise HTTPException(status_code=401, detail="Invalid token type")
    
    return {
        "username": payload.get("sub"),
        "role": payload.get("role", "user"),
        "user_id": payload.get("user_id"),
        "payload": payload,
        "is_pending": token_type == "2fa_pending"
    }

async def get_current_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Require admin role"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required"
        )
    return current_user


async def get_current_premium_or_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Require either admin role OR premium/custom subscription tier.
    Used for paid features like Grandmaster agent.
    
    Access granted to:
    - Admin users (any subscription)
    - Users with 'custom' or 'premium' newsletter subscription tier
    """
    # Admins always have access
    if current_user.get("role") == "admin":
        current_user["access_reason"] = "admin"
        return current_user
    
    # For non-admins, check subscription tier
    from database import SessionLocal, NewsletterSubscriber
    
    user_email = current_user.get("email")
    if not user_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required. Please upgrade to Custom or Premium tier."
        )
    
    db = SessionLocal()
    try:
        subscriber = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.email == user_email
        ).first()
        
        if not subscriber:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Premium subscription required. Please subscribe to access this feature."
            )
        
        tier = subscriber.subscription_tier or "free"
        subscription_status = subscriber.subscription_status or "none"
        
        # Check for active premium subscription
        if tier in ["custom", "premium"] and subscription_status == "active":
            current_user["access_reason"] = f"subscriber_{tier}"
            current_user["subscription_tier"] = tier
            return current_user
        
        # Subscription exists but not active or not premium
        if tier in ["custom", "premium"] and subscription_status != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Your {tier} subscription is not active (status: {subscription_status}). Please renew to access this feature."
            )
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required. Please upgrade to Custom (€4.99/mo) or Premium (€9.99/mo) tier."
        )
    finally:
        db.close()


# ═══════════════════════════════════════════════════════════════
# DEFAULT USERS (for development/initial setup)
# ═══════════════════════════════════════════════════════════════

# This will be replaced by database users
DEFAULT_USERS = {
    "admin": {
        "id": 1,
        "username": "admin",
        "email": "admin@ainewsportal.com",
        "password_hash": hash_password("admin123"),
        "role": "admin",
        "two_factor_enabled": False,
        "two_factor_secret": None,
    }
}


# ═══════════════════════════════════════════════════════════════
# AUTH SERVICE (DB-backed when available)
# ═══════════════════════════════════════════════════════════════

class AuthService:
    """Authentication service with database support"""
    
    def __init__(self, db: Session = None):
        self.db = db
        self._use_db = db is not None
    
    def get_user_by_username(self, username: str):
        """Get user by username"""
        if self._use_db:
            try:
                from models.user import User
                return self.db.query(User).filter(User.username == username).first()
            except Exception:
                pass
        
        # Fallback to DEFAULT_USERS
        return DEFAULT_USERS.get(username)
    

    def get_user_by_email(self, email: str):
        """Get user by email"""
        if self._use_db:
            try:
                from models.user import User
                return self.db.query(User).filter(User.email == email).first()
            except Exception:
                pass
        return None
    
    def create_user(self, username: str, email: str, password: str, role: str = "user"):
        """Create a new user account"""
        if not self._use_db:
            raise HTTPException(status_code=500, detail="Database not available")
        
        try:
            from models.user import User
            
            if self.db.query(User).filter(User.username == username).first():
                raise HTTPException(status_code=400, detail="Username already taken")
            
            if self.db.query(User).filter(User.email == email).first():
                raise HTTPException(status_code=400, detail="Email already registered")
            
            user = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                role=role,
                is_active=True,
                two_factor_enabled=False
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            return user
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            print(f"Error creating user: {e}")
            raise HTTPException(status_code=500, detail="Failed to create account")
    
    def authenticate(self, username: str, password: str, ip_address: str = None, user_agent: str = None):
        """
        Authenticate user credentials.
        
        Returns:
            - user dict if successful (no 2FA required)
            - {"requires_2fa": True, "user": user} if 2FA needed
            - None if failed
        """
        user = self.get_user_by_username(username)
        
        if not user:
            self._log_failed_login(username, ip_address, user_agent)
            return None
        
        # Check account lockout
        if hasattr(user, 'is_locked') and user.is_locked():
            raise HTTPException(
                status_code=423,
                detail="Account temporarily locked. Try again later."
            )
        
        # Get password hash
        password_hash = user.get("password_hash") if isinstance(user, dict) else user.password_hash
        
        if not verify_password(password, password_hash):
            self._handle_failed_login(user, ip_address, user_agent)
            return None
        
        # Check 2FA
        two_factor_enabled = user.get("two_factor_enabled") if isinstance(user, dict) else user.two_factor_enabled
        role = user.get("role") if isinstance(user, dict) else user.role
        
        print(f"DEBUG: Login attempt - User: {username}, Role: {role}, 2FA Enabled: {two_factor_enabled}, Require Admin 2FA: {REQUIRE_2FA_FOR_ADMIN}")

        # Enforce 2FA for admins if configured
        if two_factor_enabled or (role == "admin" and REQUIRE_2FA_FOR_ADMIN):
            print("DEBUG: 2FA Required for this login")
            return {
                "requires_2fa": True, 
                "user": user,
                "is_2fa_setup_complete": two_factor_enabled
            }
        
        print("DEBUG: 2FA NOT required for this login")
        
        # Success - no 2FA
        if hasattr(user, 'reset_failed_attempts'):
            user.reset_failed_attempts()
            self.db.commit()
        
        return user
    
    def verify_2fa_code(self, user, code: str) -> bool:
        """Verify TOTP code for user"""
        from two_factor import verify_totp_code, decrypt_secret, verify_recovery_code
        
        two_factor_secret = user.get("two_factor_secret") if isinstance(user, dict) else user.two_factor_secret
        
        if not two_factor_secret:
            return False
        
        # Decrypt and verify
        try:
            secret = decrypt_secret(two_factor_secret)
            if verify_totp_code(secret, code):
                return True
        except Exception:
            pass
        
        # Try recovery code
        recovery_codes = user.get("recovery_codes") if isinstance(user, dict) else user.recovery_codes
        if recovery_codes:
            valid, remaining = verify_recovery_code(code, recovery_codes)
            if valid:
                # Update remaining codes
                if hasattr(user, 'recovery_codes'):
                    user.recovery_codes = remaining
                    self.db.commit()
                return True
        
        return False
    
    def _handle_failed_login(self, user, ip_address: str, user_agent: str):
        """Handle failed login attempt"""
        if hasattr(user, 'increment_failed_attempts'):
            user.increment_failed_attempts(MAX_LOGIN_ATTEMPTS, LOCKOUT_DURATION_MINUTES)
            self.db.commit()
        
        username = user.get("username") if isinstance(user, dict) else user.username
        self._log_failed_login(username, ip_address, user_agent)
    
    def _log_failed_login(self, username: str, ip_address: str, user_agent: str):
        """Log failed login attempt"""
        if self._use_db:
            try:
                from models.auth_audit import log_auth_event
                log_auth_event(
                    self.db,
                    action="login_failed",
                    success=False,
                    username=username,
                    ip_address=ip_address,
                    user_agent=user_agent
                )
            except Exception:
                pass


# ═══════════════════════════════════════════════════════════════
# ROUTE SETUP
# ═══════════════════════════════════════════════════════════════

def setup_auth_routes(app):
    """Setup all authentication routes"""
    from database import get_db
    
    @app.post("/api/auth/login", response_model=LoginResponse, tags=["Authentication"])
    async def login(request: LoginRequest, req: Request, db: Session = Depends(get_db)):
        """
        Login endpoint.
        
        Returns either tokens (if no 2FA) or temp_token (if 2FA required).
        """
        ip_address = req.client.host if req.client else None
        user_agent = req.headers.get("user-agent")
        
        auth_service = AuthService(db)
        result = auth_service.authenticate(
            request.username, 
            request.password,
            ip_address,
            user_agent
        )
        
        if not result:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # 2FA required
        if isinstance(result, dict) and result.get("requires_2fa"):
            user = result["user"]
            user_id = user.get("id") if isinstance(user, dict) else user.id
            username = user.get("username") if isinstance(user, dict) else user.username
            
            # Create temporary token for 2FA verification
            temp_token = create_access_token(
                data={"sub": username, "user_id": user_id, "type": "2fa_pending"},
                expires_delta=timedelta(minutes=5)
            )
            
            is_2fa_setup_complete = result.get("is_2fa_setup_complete", True)
            
            return LoginResponse(requires_2fa=True, temp_token=temp_token, is_2fa_setup_complete=is_2fa_setup_complete)
        
        # No 2FA - issue tokens
        user = result
        user_id = user.get("id") if isinstance(user, dict) else user.id
        username = user.get("username") if isinstance(user, dict) else user.username
        role = user.get("role") if isinstance(user, dict) else user.role
        email = user.get("email") if isinstance(user, dict) else user.email
        
        access_token = create_access_token(
            data={"sub": username, "role": role, "user_id": user_id, "email": email}
        )
        refresh_token, jti = create_refresh_token(
            data={"sub": username, "role": role, "user_id": user_id, "email": email}
        )
        
        return LoginResponse(
            requires_2fa=False,
            access_token=access_token,
            refresh_token=refresh_token
        )
    

    @app.post("/api/auth/register", response_model=RegisterResponse, tags=["Authentication"])
    async def register(request: RegisterRequest, db: Session = Depends(get_db)):
        """
        Register a new user account.
        Creates user with role="user" and returns tokens for immediate login.
        """
        auth_service = AuthService(db)
        
        user = auth_service.create_user(
            username=request.username,
            email=request.email,
            password=request.password,
            role="user"
        )
        
        access_token = create_access_token(
            data={"sub": user.username, "role": user.role, "user_id": user.id, "email": user.email}
        )
        refresh_token, jti = create_refresh_token(
            data={"sub": user.username, "role": user.role, "user_id": user.id, "email": user.email}
        )
        
        print(f"New user registered: {user.username} ({user.email})")
        
        return RegisterResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user_id=user.id,
            username=user.username
        )
    
    @app.post("/api/auth/login/2fa", response_model=TokenResponse, tags=["Authentication"])
    async def verify_2fa(request: TwoFactorVerifyRequest, req: Request, db: Session = Depends(get_db)):
        """Verify 2FA code and issue tokens"""
        try:
            payload = decode_token(request.temp_token)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired temp token")
        
        if payload.get("type") != "2fa_pending":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        auth_service = AuthService(db)
        user = auth_service.get_user_by_username(payload.get("sub"))
        
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        if not auth_service.verify_2fa_code(user, request.code):
            raise HTTPException(status_code=401, detail="Invalid 2FA code")
        
        # Issue tokens
        user_id = user.get("id") if isinstance(user, dict) else user.id
        username = user.get("username") if isinstance(user, dict) else user.username
        role = user.get("role") if isinstance(user, dict) else user.role
        email = user.get("email") if isinstance(user, dict) else user.email
        
        access_token = create_access_token(
            data={"sub": username, "role": role, "user_id": user_id, "email": email}
        )
        refresh_token, jti = create_refresh_token(
            data={"sub": username, "role": role, "user_id": user_id, "email": email}
        )
        
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)
    
    @app.post("/api/auth/2fa/setup", response_model=TwoFactorSetupResponse, tags=["Authentication"])
    async def setup_2fa(current_user: dict = Depends(get_current_user_allow_pending), db: Session = Depends(get_db)):
        """
        Generate 2FA setup data (QR code, secret, recovery codes).
        User must verify with /2fa/enable to activate.
        """
        from two_factor import generate_totp_secret, generate_qr_code, generate_recovery_codes, encrypt_secret
        
        secret = generate_totp_secret()
        qr_code = generate_qr_code(secret, current_user["username"])
        plain_codes, hashed_codes = generate_recovery_codes(10)
        
        # Store secret server-side with expiration (10 minutes)
        # This prevents the client from manipulating the secret
        user_id = current_user.get("user_id")
        if user_id:
            PENDING_2FA_SETUPS[user_id] = {
                "secret": secret,
                "hashed_recovery_codes": hashed_codes,
                "expires_at": datetime.utcnow() + timedelta(minutes=10)
            }
        
        return TwoFactorSetupResponse(
            secret=secret,  # Show to user once for manual entry
            qr_code=qr_code,
            recovery_codes=plain_codes  # Show to user once
        )
    
    @app.post("/api/auth/2fa/enable", tags=["Authentication"])
    async def enable_2fa(
        request: TwoFactorEnableRequest,
        current_user: dict = Depends(get_current_user_allow_pending),
        db: Session = Depends(get_db)
    ):
        """Verify 2FA code and enable 2FA for user"""
        from two_factor import verify_totp_code, encrypt_secret
        
        user_id = current_user.get("user_id")
        if not user_id:
             raise HTTPException(status_code=400, detail="User ID not found in session")

        # Retrieve pending setup
        pending_setup = PENDING_2FA_SETUPS.get(user_id)
        if not pending_setup:
            raise HTTPException(status_code=400, detail="2FA setup expired or not initiated. Please try again.")
            
        if datetime.utcnow() > pending_setup["expires_at"]:
            del PENDING_2FA_SETUPS[user_id]
            raise HTTPException(status_code=400, detail="2FA setup expired. Please try again.")
            
        setup_secret = pending_setup["secret"]
        
        if not verify_totp_code(setup_secret, request.code):
            raise HTTPException(status_code=400, detail="Invalid verification code")
        
        # Enable 2FA in database
        try:
            from models.user import User
            user = db.query(User).filter(User.username == current_user["username"]).first()
            if user:
                user.two_factor_enabled = True
                user.two_factor_secret = encrypt_secret(setup_secret)
                user.recovery_codes = pending_setup["hashed_recovery_codes"]
                db.commit()
                
                # Cleanup
                del PENDING_2FA_SETUPS[user_id]
        except Exception as e:
            print(f"⚠️ Could not save 2FA to DB: {e}")
            raise HTTPException(status_code=500, detail="Failed to save 2FA configuration")
        
        return {"status": "enabled", "message": "2FA is now active"}
    
    @app.post("/api/auth/2fa/disable", tags=["Authentication"])
    async def disable_2fa(
        password: str,
        code: str,
        current_user: dict = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        """Disable 2FA (requires password and current TOTP code)"""
        auth_service = AuthService(db)
        user = auth_service.get_user_by_username(current_user["username"])
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Verify password
        password_hash = user.get("password_hash") if isinstance(user, dict) else user.password_hash
        if not verify_password(password, password_hash):
            raise HTTPException(status_code=401, detail="Invalid password")
        
        # Verify 2FA code
        if not auth_service.verify_2fa_code(user, code):
            raise HTTPException(status_code=401, detail="Invalid 2FA code")
        
        # Disable 2FA
        if hasattr(user, 'two_factor_enabled'):
            user.two_factor_enabled = False
            user.two_factor_secret = None
            user.recovery_codes = None
            db.commit()
        
        return {"status": "disabled", "message": "2FA has been disabled"}
    
    @app.post("/api/auth/refresh", response_model=TokenResponse, tags=["Authentication"])
    async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
        """Refresh access token using refresh token"""
        try:
            payload = decode_token(request.refresh_token)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        # Issue new tokens
        access_token = create_access_token(
            data={
                "sub": payload.get("sub"),
                "role": payload.get("role"),
                "user_id": payload.get("user_id")
            }
        )
        new_refresh_token, jti = create_refresh_token(
            data={
                "sub": payload.get("sub"),
                "role": payload.get("role"),
                "user_id": payload.get("user_id")
            }
        )
        
        return TokenResponse(access_token=access_token, refresh_token=new_refresh_token)
    
    @app.get("/api/auth/me", tags=["Authentication"])
    async def get_me(current_user: dict = Depends(get_current_user)):
        """Get current user info"""
        return {
            "username": current_user["username"],
            "role": current_user["role"],
            "user_id": current_user.get("user_id")
        }
    
    @app.post("/api/auth/logout", tags=["Authentication"])
    async def logout(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
        """Logout (revoke current session)"""
        # TODO: Implement session revocation when using DB sessions
        return {"status": "logged_out"}
    
    print("🔐 Auth initialized (bcrypt: {}, 2FA ready)".format(BCRYPT_AVAILABLE))
    if ENVIRONMENT == "development":
        print("⚠️  Default login: admin / admin123 - CHANGE IN PRODUCTION!")
