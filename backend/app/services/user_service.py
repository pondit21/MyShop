"""
MyShop - User Service (Business Logic Layer)
=============================================
Service Layer এর কাজ:
  - Business logic এখানে থাকে
  - Repository call করে data নেয়/দেয়
  - Password hashing এখানে হয়
  - Validation এখানে হয়
  - API route শুধু Service call করে

Architecture flow:
  API Route → Service → Repository → Database
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Session
from fastapi import HTTPException, status

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.repositories.user_repository import UserRepository


class UserService:
    """
    User-সম্পর্কিত সব business logic এখানে।
    """

    def __init__(self, session: Session):
        self.repo = UserRepository(session)

    # ── CREATE USER ───────────────────────────────────────────────────────────
    def create_user(self, data: UserCreate) -> UserResponse:
        """
        নতুন user তৈরি করে।
        1. Email duplicate check
        2. Password hash
        3. User object তৈরি
        4. Database-এ save
        """
        # Email ইতিমধ্যে আছে কিনা check
        existing = self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="এই email দিয়ে account ইতিমধ্যে আছে।",
            )

        # Password hash করে store (plain text কখনো না)
        user = User(
            full_name=data.full_name,
            email=data.email,
            hashed_password=hash_password(data.password),
            role=data.role,
        )

        saved_user = self.repo.create(user)
        return UserResponse.model_validate(saved_user)

    # ── GET USER by ID ────────────────────────────────────────────────────────
    def get_user(self, user_id: uuid.UUID) -> UserResponse:
        """UUID দিয়ে user খোঁজে। না পেলে 404 error।"""
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User পাওয়া যায়নি।",
            )
        return UserResponse.model_validate(user)

    # ── GET ALL USERS ─────────────────────────────────────────────────────────
    def get_all_users(self, skip: int = 0, limit: int = 20) -> dict:
        """সব users-এর list pagination সহ।"""
        users = self.repo.get_all(skip=skip, limit=limit)
        total = self.repo.count()
        return {
            "users": [UserResponse.model_validate(u) for u in users],
            "total": total,
        }

    # ── UPDATE USER ───────────────────────────────────────────────────────────
    def update_user(self, user_id: uuid.UUID, data: UserUpdate) -> UserResponse:
        """User information update করে।"""
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User পাওয়া যায়নি।",
            )

        # শুধু পাঠানো fields update হবে (partial update)
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        user.updated_at = datetime.now(timezone.utc)
        updated = self.repo.update(user)
        return UserResponse.model_validate(updated)

    # ── DELETE USER ───────────────────────────────────────────────────────────
    def delete_user(self, user_id: uuid.UUID) -> dict:
        """User delete করে।"""
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User পাওয়া যায়নি।",
            )
        self.repo.delete(user)
        return {"message": "User সফলভাবে delete হয়েছে।"}

