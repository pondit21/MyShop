"""
MyShop - User Model
=====================
সব ধরনের user (Customer, Vendor, Admin, SuperAdmin) এই table-এ।
Role দিয়ে পার্থক্য করা হয়।
"""

import uuid
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.vendor import Vendor
    from app.models.order import Order


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    """
    users table — সব ধরনের user এখানে।

    Relationships:
      - vendor   : একজন user একটি vendor store রাখতে পারে
      - orders   : একজন customer অনেক order করতে পারে
    """
    __tablename__ = "users"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Identity ─────────────────────────────────────────────────────────────
    full_name: str = Field(max_length=100)
    email: str = Field(unique=True, index=True, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    hashed_password: str = Field(max_length=255)

    # ── Role & Status ─────────────────────────────────────────────────────────
    # role: customer | vendor | admin | superadmin
    role: str = Field(default="customer", max_length=20, index=True)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)  # email verification

    # ── Profile ───────────────────────────────────────────────────────────────
    avatar_url: Optional[str] = Field(default=None, max_length=500)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    last_login: Optional[datetime] = Field(default=None)

    # ── Relationships ─────────────────────────────────────────────────────────
    vendor: Optional["Vendor"] = Relationship(back_populates="user")
    orders: list["Order"] = Relationship(back_populates="customer")
