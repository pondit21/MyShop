"""
MyShop - Pydantic Schemas (Request & Response)
================================================
Schema = API-র input/output data shape।
Model  = Database table।

এই দুটো আলাদা রাখা হয় কারণ:
  - API-তে password পাঠানো যায়, কিন্তু response-এ দেখানো যায় না
  - Database-এ hashed_password থাকে, API-তে plain password আসে
"""

import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel


# ── User তৈরির জন্য Request Schema ───────────────────────────────────────────
class UserCreate(SQLModel):
    """
    POST /users → নতুন user তৈরির সময় এই data আসবে।
    password plain text আসবে — service layer hash করবে।
    """
    full_name: str
    email: str
    password: str
    role: str = "customer"


# ── User Update করার জন্য Request Schema ─────────────────────────────────────
class UserUpdate(SQLModel):
    """
    PATCH /users/{id} → user update করার সময়।
    Optional কারণ partial update সম্ভব।
    """
    full_name: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None


# ── API Response Schema ───────────────────────────────────────────────────────
class UserResponse(SQLModel):
    """
    API response-এ user data এভাবে দেখাবে।
    hashed_password কখনো response-এ থাকবে না।
    """
    id: uuid.UUID
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}  # ORM object থেকে convert করতে


# ── List Response ─────────────────────────────────────────────────────────────
class UserListResponse(SQLModel):
    """একাধিক user response করার জন্য।"""
    users: list[UserResponse]
    total: int

