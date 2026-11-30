"""
MyShop - Payment Model
========================
Payment = একটি Order-এর জন্য payment তথ্য।

Supported methods:
  - bkash    (bKash merchant API)
  - nagad    (Nagad merchant API)
  - cod      (Cash on Delivery)

Security Rules:
  ❌ Frontend payment success message কখনো বিশ্বাস করা যাবে না।
  ✅ সব payment server-side verify করতে হবে।
  ✅ Webhook দিয়ে payment status update হবে।

Relationship:
  Order (1) ──→ (1) Payment
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.order import Order


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Payment(SQLModel, table=True):
    """
    payments table — payment transaction তথ্য।

    status: pending | completed | failed | refunded | cancelled
    """
    __tablename__ = "payments"

    # ── Primary Key ──────────────────────────────────────────────────────────
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )

    # ── Foreign Key → orders ──────────────────────────────────────────────────
    order_id: uuid.UUID = Field(
        foreign_key="orders.id",
        unique=True,   # একটি order-এ একটিই payment record
        index=True,
    )

    # ── Payment Method ────────────────────────────────────────────────────────
    method: str = Field(max_length=20, index=True)
    # bkash | nagad | cod

    # ── Status ────────────────────────────────────────────────────────────────
    status: str = Field(default="pending", max_length=20, index=True)

    # ── Amount ────────────────────────────────────────────────────────────────
    amount: Decimal = Field(decimal_places=2, max_digits=12)
    currency: str = Field(default="BDT", max_length=5)

    # ── Provider Transaction Info ─────────────────────────────────────────────
    # bKash বা Nagad থেকে যে transaction ID আসে
    transaction_id: Optional[str] = Field(
        default=None, max_length=200, unique=True, index=True
    )
    provider_reference: Optional[str] = Field(default=None, max_length=200)
    # payment provider-এর নিজস্ব reference number

    # ── Idempotency ───────────────────────────────────────────────────────────
    # একই payment দুইবার process হওয়া ঠেকানোর জন্য
    idempotency_key: Optional[str] = Field(
        default=None, max_length=200, unique=True, index=True
    )

    # ── Webhook ───────────────────────────────────────────────────────────────
    webhook_received_at: Optional[datetime] = Field(default=None)
    webhook_verified: bool = Field(default=False)

    # ── Refund ────────────────────────────────────────────────────────────────
    refund_amount: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=12)
    refunded_at: Optional[datetime] = Field(default=None)
    refund_reason: Optional[str] = Field(default=None, max_length=500)

    # ── Failure Info ──────────────────────────────────────────────────────────
    failure_reason: Optional[str] = Field(default=None, max_length=500)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    paid_at: Optional[datetime] = Field(default=None)

    # ── Relationships ─────────────────────────────────────────────────────────
    order: Optional["Order"] = Relationship(back_populates="payment")

