"""
MyShop - Vendor Model
=======================
Vendor = যারা MyShop-এ পণ্য বিক্রি করে।
প্রতিটি Vendor একজন User-এর সাথে যুক্ত।

Relationship:
  User (1) ──→ (1) Vendor
  Vendor (1) ──→ (many) Product
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.product import Product


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Vendor(SQLModel, table=True):
    """
    vendors table — vendor store-এর তথ্য।

    status: pending | approved | suspended | rejected
    commission_rate: MyShop যত % কমিশন নেবে
    """
    __tablename__ = "vendors"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Foreign Key → users ───────────────────────────────────────────────────
    user_id: uuid.UUID = Field(
        foreign_key="users.id",
        unique=True,   # একজন user শুধু একটি vendor হতে পারে
        index=True,
    )

    # ── Store Info ────────────────────────────────────────────────────────────
    store_name: str = Field(max_length=150, index=True)
    store_slug: str = Field(max_length=150, unique=True, index=True)  # URL-friendly নাম
    description: Optional[str] = Field(default=None, max_length=1000)
    logo_url: Optional[str] = Field(default=None, max_length=500)
    banner_url: Optional[str] = Field(default=None, max_length=500)

    # ── Contact ───────────────────────────────────────────────────────────────
    business_email: Optional[str] = Field(default=None, max_length=255)
    business_phone: Optional[str] = Field(default=None, max_length=20)
    business_address: Optional[str] = Field(default=None, max_length=500)

    # ── Status & Commission ───────────────────────────────────────────────────
    status: str = Field(default="pending", max_length=20, index=True)
    commission_rate: Decimal = Field(default=Decimal("10.00"), decimal_places=2, max_digits=5)
    # commission_rate: 10.00 মানে ১০%

    # ── Balance ───────────────────────────────────────────────────────────────
    balance: Decimal = Field(default=Decimal("0.00"), decimal_places=2, max_digits=12)
    # vendor-এর account-এ বর্তমান টাকা

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    approved_at: Optional[datetime] = Field(default=None)

    # ── Relationships ─────────────────────────────────────────────────────────
    user: Optional["User"] = Relationship(back_populates="vendor")
    products: list["Product"] = Relationship(back_populates="vendor")

