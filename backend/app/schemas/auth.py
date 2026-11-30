"""
MyShop - Authentication Schemas
==================================
Register, Login, এবং JWT Token response-এর জন্য Pydantic schemas।
"""

import re
from typing import Optional
from pydantic import BaseModel, Field, field_validator


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterRequest(BaseModel):
    """নতুন user registration-এর request schema।"""
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("সঠিক email address দিন।")
        return cleaned

    @field_validator("full_name")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        return value.strip()


class LoginRequest(BaseModel):
    """JSON body দিয়ে login করার schema।"""
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class TokenResponse(BaseModel):
    """Login বা Refresh-এর পর ফেরত দেওয়া JWT token response।"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class RefreshTokenRequest(BaseModel):
    """নতুন access token নেওয়ার জন্য refresh token request।"""
    refresh_token: str

