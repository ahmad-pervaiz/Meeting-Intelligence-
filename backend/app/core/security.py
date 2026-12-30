"""Password hashing and JWT bearer tokens for the auth subsystem."""
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from passlib.context import CryptContext

from .config import settings

_pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Hash a plaintext password with bcrypt."""
    return _pwd_ctx.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Constant-time compare of a plaintext guess against a stored bcrypt hash."""
    try:
        return _pwd_ctx.verify(plain, hashed)
    except ValueError:
        # Corrupt hash column - treat as auth failure instead of 500.
        return False


def create_access_token(subject: str, extra_claims: Optional[dict] = None) -> str:
    """Issue a signed JWT with 'sub' + optional claims, expiring per settings."""
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)).timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Validate signature and expiry, return the payload dict. Raises jwt.PyJWTError on failure."""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
