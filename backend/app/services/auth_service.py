"""
MyShop - Authentication Service
==================================
Register, Login, এবং Token Refresh-এর business logic।
"""

import uuid
from datetime import datetime, timezone

import jwt
from fastapi import HTTPException, status
from sqlmodel import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserResponse


class AuthService:
    """Authentication business logic."""

    def __init__(self, session: Session):
        self.repo = UserRepository(session)

    def _build_tokens(self, user: User) -> TokenResponse:
        """User-এর জন্য access এবং refresh token pair তৈরি করে।"""
        access_token = create_access_token(subject=user.id, role=user.role)
        refresh_token = create_refresh_token(subject=user.id)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    def register(self, data: RegisterRequest) -> UserResponse:
        """
        নতুন customer account তৈরি করে।
        Security rule: Public registration থেকে সবসময় role='customer' হবে;
        কেউ নিজে থেকে admin/superadmin হতে পারবে না।
        """
        existing = self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="এই email দিয়ে ইতিমধ্যে account খোলা আছে।",
            )

        user = User(
            full_name=data.full_name,
            email=data.email,
            phone=data.phone,
            hashed_password=hash_password(data.password),
            role="customer",
        )
        saved_user = self.repo.create(user)
        return UserResponse.model_validate(saved_user)

    def login(self, email: str, password: str) -> TokenResponse:
        """
        Email ও password যাচাই করে JWT tokens দেয়।
        Security rule: Email ভুল নাকি password ভুল তা আলাদা করে বলা যাবে না।
        """
        user = self.repo.get_by_email(email.strip().lower())
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email অথবা password ভুল হয়েছে।",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="আপনার account টি নিষ্ক্রিয় (inactive) করা হয়েছে।",
            )

        user.last_login = datetime.now(timezone.utc)
        self.repo.update(user)
        return self._build_tokens(user)

    def refresh_tokens(self, refresh_token: str) -> TokenResponse:
        """Valid refresh token যাচাই করে নতুন access ও refresh token দেয়।"""
        invalid_exc = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalid বা মেয়াদ শেষ হয়ে গেছে।",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise invalid_exc
            sub = payload.get("sub")
            if not sub:
                raise invalid_exc
            user_id = uuid.UUID(sub)
        except (jwt.PyJWTError, ValueError):
            raise invalid_exc

        user = self.repo.get_by_id(user_id)
        if not user or not user.is_active:
            raise invalid_exc

        return self._build_tokens(user)

