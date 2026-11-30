"""
MyShop - Category Model
=========================
পণ্যের Category।
Self-referencing: Category-র ভেতরে Sub-category থাকতে পারে।

উদাহরণ:
  Electronics (parent)
    └── Mobile Phones (child)
         └── Smartphones (grandchild)
"""

import uuid
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.product import Product


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Category(SQLModel, table=True):
    """
    categories table — পণ্যের বিভাগ।

    parent_id: NULL হলে root category, নইলে sub-category।
    """
    __tablename__ = "categories"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Self-referencing Foreign Key (Sub-category) ───────────────────────────
    parent_id: Optional[uuid.UUID] = Field(
        default=None,
        foreign_key="categories.id",
        index=True,
    )

    # ── Category Info ─────────────────────────────────────────────────────────
    name: str = Field(max_length=100, index=True)
    slug: str = Field(max_length=100, unique=True, index=True)
    description: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)
    icon: Optional[str] = Field(default=None, max_length=100)  # icon class নাম
    sort_order: int = Field(default=0)      # কোন order-এ দেখাবে
    is_active: bool = Field(default=True)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    # ── Relationships ─────────────────────────────────────────────────────────
    products: list["Product"] = Relationship(back_populates="category")

