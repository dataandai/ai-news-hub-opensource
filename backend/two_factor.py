"""
TOTP-based Two-Factor Authentication

Provides:
- TOTP secret generation
- QR code generation for authenticator apps
- Code verification
- Recovery codes generation
"""
import pyotp
import qrcode
import io
import base64
import secrets
import hashlib
import os
from typing import List, Tuple
from cryptography.fernet import Fernet

# Environment config
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
ENCRYPTION_KEY = os.getenv("TWO_FACTOR_ENCRYPTION_KEY", "")
TOTP_ISSUER = os.getenv("TOTP_ISSUER", "AI News Portal")

# SECURITY: Enforce strong encryption key in production
if ENVIRONMENT == "production":
    if not ENCRYPTION_KEY or len(ENCRYPTION_KEY) < 32:
        raise ValueError(
            "🔒 SECURITY ERROR: TWO_FACTOR_ENCRYPTION_KEY must be at least 32 characters in production! "
            "Generate with: python -c \"import secrets; print(secrets.token_hex(16))\""
        )
else:
    # Development fallback
    if not ENCRYPTION_KEY:
        ENCRYPTION_KEY = "dev_2fa_key_32_characters_here!"
        print("⚠️ Using development 2FA encryption key - DO NOT USE IN PRODUCTION")


def _get_cipher():
    """Get Fernet cipher for encryption/decryption"""
    # Ensure key is proper format for Fernet (32 bytes, base64 encoded)
    key = ENCRYPTION_KEY.encode()
    if len(key) < 32:
        key = key.ljust(32, b'=')
    elif len(key) > 32:
        key = key[:32]
    
    # Fernet expects base64-encoded 32-byte key
    key_b64 = base64.urlsafe_b64encode(key)
    return Fernet(key_b64)


def generate_totp_secret() -> str:
    """
    Generate a new TOTP secret for 2FA setup.
    
    Returns:
        Random base32-encoded secret
    """
    return pyotp.random_base32()


def encrypt_secret(secret: str) -> str:
    """
    Encrypt TOTP secret for database storage.
    
    Args:
        secret: Plain TOTP secret
        
    Returns:
        Encrypted secret (base64 string)
    """
    cipher = _get_cipher()
    encrypted = cipher.encrypt(secret.encode())
    return encrypted.decode()


def decrypt_secret(encrypted: str) -> str:
    """
    Decrypt TOTP secret from database.
    
    Args:
        encrypted: Encrypted secret from DB
        
    Returns:
        Plain TOTP secret
    """
    cipher = _get_cipher()
    decrypted = cipher.decrypt(encrypted.encode())
    return decrypted.decode()


def verify_totp_code(secret: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify a TOTP code.
    
    Args:
        secret: TOTP secret (decrypted)
        code: 6-digit code from user
        valid_window: Number of 30-second windows to accept (±30s per window)
        
    Returns:
        True if code is valid
    """
    totp = pyotp.TOTP(secret)
    return totp.verify(code, valid_window=valid_window)


def generate_qr_code(secret: str, username: str, issuer: str = None) -> str:
    """
    Generate QR code image for authenticator app setup.
    
    Args:
        secret: TOTP secret
        username: User's username/email for display
        issuer: App name (default: AI News Portal)
        
    Returns:
        Base64-encoded PNG image
    """
    issuer = issuer or TOTP_ISSUER
    totp = pyotp.TOTP(secret)
    uri = totp.provisioning_uri(name=username, issuer_name=issuer)
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return base64.b64encode(buffer.getvalue()).decode()


def generate_recovery_codes(count: int = 10) -> Tuple[List[str], List[str]]:
    """
    Generate one-time recovery codes.
    
    Args:
        count: Number of codes to generate
        
    Returns:
        Tuple of (plain_codes, hashed_codes)
        - plain_codes: Show to user once, never store
        - hashed_codes: Store in database
    """
    plain_codes = []
    hashed_codes = []
    
    for _ in range(count):
        # Generate 8-character alphanumeric code
        code = secrets.token_hex(4).upper()  # e.g., "A1B2C3D4"
        plain_codes.append(code)
        
        # Hash for storage
        hashed = hashlib.sha256(code.encode()).hexdigest()
        hashed_codes.append(hashed)
    
    return plain_codes, hashed_codes


def verify_recovery_code(code: str, hashed_codes: List[str]) -> Tuple[bool, List[str]]:
    """
    Verify and consume a recovery code.
    
    Args:
        code: Code from user
        hashed_codes: List of hashed codes from DB
        
    Returns:
        Tuple of (is_valid, remaining_hashed_codes)
    """
    code_hash = hashlib.sha256(code.upper().encode()).hexdigest()
    
    if code_hash in hashed_codes:
        # Remove used code
        remaining = [h for h in hashed_codes if h != code_hash]
        return True, remaining
    
    return False, hashed_codes


def get_current_code(secret: str) -> str:
    """
    Get the current TOTP code (for testing/debugging only).
    
    Args:
        secret: TOTP secret
        
    Returns:
        Current 6-digit code
    """
    totp = pyotp.TOTP(secret)
    return totp.now()
