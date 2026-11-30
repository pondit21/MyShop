"""
MyShop - Product Model
========================
Vendor-এর পণ্য।

Relationships:
  Vendor (1) ──→ (many) Product
  Category (1) ──→ (many) Product
  Product (1) ──→ (many) OrderItem
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.vendor import Vendor
    from app.models.category import Category
    from app.models.order import OrderItem


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Product(SQLModel, table=True):
    """
    products table — পণ্যের সব তথ্য।

    status: draft | active | inactive | out_of_stock | rejected
    """
    __tablename__ = "products"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Foreign Keys ─────────────────────────────────────────────────────────
    vendor_id: uuid.UUID = Field(
        foreign_key="vendors.id",
        index=True,
    )
    category_id: Optional[uuid.UUID] = Field(
        default=None,
        foreign_key="categories.id",
        index=True,
    )

    # ── Product Info ──────────────────────────────────────────────────────────
    name: str = Field(max_length=255, index=True)
    slug: str = Field(max_length=255, unique=True, index=True)
    description: Optional[str] = Field(default=None)       # long text
    short_description: Optional[str] = Field(default=None, max_length=500)
    sku: Optional[str] = Field(default=None, max_length=100, unique=True, index=True)
    # SKU = Stock Keeping Unit (পণ্যের unique code)

    # ── Pricing (Decimal ব্যবহার করা হয়েছে — টাকার হিসাবে float ব্যবহার করা যাবে না) ──
    price: Decimal = Field(decimal_places=2, max_digits=12)
    # মূল দাম
    sale_price: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    # ছাড়ের দাম (থাকলে এটাই দেখাবে)
    cost_price: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    # পণ্য কিনতে কত লেগেছে (vendor জানে, customer দেখবে না)

    # ── Inventory ─────────────────────────────────────────────────────────────
    stock_quantity: int = Field(default=0)
    low_stock_threshold: int = Field(default=5)  # এর নিচে গেলে alert দেবে

    # ── Status & Visibility ───────────────────────────────────────────────────
    status: str = Field(default="draft", max_length=20, index=True)
    is_featured: bool = Field(default=False)  # homepage-এ দেখানো হবে কিনা
    is_digital: bool = Field(default=False)   # digital product হলে shipping নেই

    # ── SEO ───────────────────────────────────────────────────────────────────
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    tags: Optional[str] = Field(default=None, max_length=500)  # comma separated

    # ── Stats ─────────────────────────────────────────────────────────────────
    total_sold: int = Field(default=0)
    rating_avg: Decimal = Field(default=Decimal("0.0"), decimal_places=1, max_digits=3)
    rating_count: int = Field(default=0)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    # ── Relationships ─────────────────────────────────────────────────────────
    vendor: Optional["Vendor"] = Relationship(back_populates="products")
    category: Optional["Category"] = Relationship(back_populates="products")
    order_items: list["OrderItem"] = Relationship(back_populates="product")

