"""
MyShop - Security Utilities (Password Hashing & JWT)
=====================================================
এই file-এ দুটি প্রধান নিরাপত্তা কাজ হয়:
  1. Password Hashing & Verification (bcrypt ব্যবহার করে)
  2. JWT Token তৈরি এবং যাচাই (PyJWT ব্যবহার করে)

কখনো plain password database-এ store করা যাবে না।
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from app.core.config import settings


# ── Password Hashing (bcrypt) ────────────────────────────────────────────────
def hash_password(password: str) -> str:
    """
    Plain password কে bcrypt দিয়ে নিরাপদভাবে hash করে।
    প্রতিবার আলাদা random salt ব্যবহার হয়।
    """
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Login-এর সময় user-এর দেওয়া password ও database-এর hash মিলিয়ে দেখে।
    মিললে True, না মিললে বা hash format ভুল হলে False।
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        return False


# ── JWT Token Creation & Verification ────────────────────────────────────────
def create_access_token(
    subject: str | uuid.UUID,
    role: str,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Short-lived Access Token তৈরি করে (default 30 minutes)।
    Payload-এ থাকে:
      - sub  : user-এর UUID
      - role : user-এর role (customer/vendor/admin/superadmin)
      - type : "access"
      - iat  : token তৈরির সময়
      - exp  : token মেয়াদ শেষ হওয়ার সময়
    """
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(
    subject: str | uuid.UUID,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Long-lived Refresh Token তৈরি করে (default 7 days)।
    Access token expire হলে নতুন access token নেওয়ার জন্য ব্যবহার হয়।
    """
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": "refresh",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """
    JWT Token decode ও verify করে।
    Token invalid বা expired হলে jwt.PyJWTError raise করবে।
    """
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )

