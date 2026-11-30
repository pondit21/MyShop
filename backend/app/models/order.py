"""
MyShop - Order & OrderItem Models
====================================
Order = একজন customer-এর purchase।
OrderItem = Order-এর ভেতরে প্রতিটি পণ্য।

একটি Order-এ অনেক OrderItem থাকতে পারে।
উদাহরণ:
  Order #001
    ├── OrderItem: 2x Mobile Phone @ ৳15,000
    └── OrderItem: 1x Charger @ ৳500
  Total: ৳30,500

Relationships:
  User (1) ──→ (many) Order
  Order (1) ──→ (many) OrderItem
  Product (1) ──→ (many) OrderItem
  Order (1) ──→ (1) Payment
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.product import Product
    from app.models.payment import Payment


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ── Order ─────────────────────────────────────────────────────────────────────
class Order(SQLModel, table=True):
    """
    orders table — customer-এর purchase order।

    status: pending | confirmed | processing | shipped | delivered | cancelled | refunded
    """
    __tablename__ = "orders"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Order Number (human-readable) ─────────────────────────────────────────
    order_number: str = Field(max_length=50, unique=True, index=True)
    # e.g., "ORD-2024-00001"

    # ── Foreign Key → users (customer) ───────────────────────────────────────
    customer_id: uuid.UUID = Field(
        foreign_key="users.id",
        index=True,
    )

    # ── Order Status ──────────────────────────────────────────────────────────
    status: str = Field(default="pending", max_length=20, index=True)

    # ── Pricing (সব টাকার হিসাব Decimal-এ) ──────────────────────────────────
    subtotal: Decimal = Field(decimal_places=2, max_digits=12)
    # পণ্যগুলোর মোট দাম (discount ছাড়া)
    discount_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2, max_digits=12)
    # coupon বা promotion-এর ছাড়
    shipping_charge: Decimal = Field(default=Decimal("0.00"), decimal_places=2, max_digits=10)
    # delivery charge
    total_amount: Decimal = Field(decimal_places=2, max_digits=12)
    # subtotal - discount + shipping = total

    # ── Shipping Address ──────────────────────────────────────────────────────
    shipping_name: str = Field(max_length=100)
    shipping_phone: str = Field(max_length=20)
    shipping_address: str = Field(max_length=500)
    shipping_city: str = Field(max_length=100)
    shipping_district: str = Field(max_length=100)
    shipping_postal_code: Optional[str] = Field(default=None, max_length=20)

    # ── Courier Tracking ─────────────────────────────────────────────────────
    courier_name: Optional[str] = Field(default=None, max_length=50)
    tracking_number: Optional[str] = Field(default=None, max_length=100)

    # ── Notes ─────────────────────────────────────────────────────────────────
    customer_note: Optional[str] = Field(default=None, max_length=500)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    confirmed_at: Optional[datetime] = Field(default=None)
    shipped_at: Optional[datetime] = Field(default=None)
    delivered_at: Optional[datetime] = Field(default=None)
    cancelled_at: Optional[datetime] = Field(default=None)

    # ── Relationships ─────────────────────────────────────────────────────────
    customer: Optional["User"] = Relationship(back_populates="orders")
    items: list["OrderItem"] = Relationship(back_populates="order")
    payment: Optional["Payment"] = Relationship(back_populates="order")


# ── Order Item ────────────────────────────────────────────────────────────────
class OrderItem(SQLModel, table=True):
    """
    order_items table — একটি order-এ প্রতিটি পণ্যের line।

    পণ্যের দাম order করার সময় snapshot নেওয়া হয়।
    কারণ: পরে দাম পরিবর্তন হলেও order history ঠিক থাকে।
    """
    __tablename__ = "order_items"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Foreign Keys ─────────────────────────────────────────────────────────
    order_id: uuid.UUID = Field(foreign_key="orders.id", index=True)
    product_id: uuid.UUID = Field(foreign_key="products.id", index=True)

    # ── Snapshot of product at time of order ──────────────────────────────────
    product_name: str = Field(max_length=255)   # order করার সময়ের নাম
    product_sku: Optional[str] = Field(default=None, max_length=100)
    unit_price: Decimal = Field(decimal_places=2, max_digits=12)  # একটার দাম
    quantity: int = Field(default=1)
    total_price: Decimal = Field(decimal_places=2, max_digits=12)  # unit_price × quantity

    # ── Relationships ─────────────────────────────────────────────────────────
    order: Optional["Order"] = Relationship(back_populates="items")
    product: Optional["Product"] = Relationship(back_populates="order_items")

