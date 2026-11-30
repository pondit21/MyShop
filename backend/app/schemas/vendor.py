"""
MyShop - Vendor Schemas
========================
Vendor আবেদন, store profile update, এবং Admin approval-এর schemas।
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, Field


class VendorApplyRequest(BaseModel):
    """Customer থেকে Vendor হওয়ার আবেদনের request schema।"""
    store_name: str = Field(min_length=3, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    business_email: Optional[str] = Field(default=None, max_length=255)
    business_phone: Optional[str] = Field(default=None, max_length=20)
    business_address: Optional[str] = Field(default=None, max_length=500)


class VendorUpdateRequest(BaseModel):
    """Vendor নিজের store-এর তথ্য update করার schema।"""
    store_name: Optional[str] = Field(default=None, min_length=3, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    logo_url: Optional[str] = Field(default=None, max_length=500)
    banner_url: Optional[str] = Field(default=None, max_length=500)
    business_email: Optional[str] = Field(default=None, max_length=255)
    business_phone: Optional[str] = Field(default=None, max_length=20)
    business_address: Optional[str] = Field(default=None, max_length=500)


class VendorApprovalRequest(BaseModel):
    """Admin কর্তৃক Vendor approve/reject/suspend করার schema।"""
    status: Literal["approved", "rejected", "suspended"]
    commission_rate: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"), le=Decimal("50.00"))


class VendorPublicResponse(BaseModel):
    """Public marketplace-এ যে store তথ্য দেখাবে (balance/commission লুকানো থাকে)।"""
    id: uuid.UUID
    store_name: str
    store_slug: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class VendorDetailResponse(VendorPublicResponse):
    """Vendor নিজে ও Admin যে সম্পূর্ণ তথ্য দেখবে।"""
    user_id: uuid.UUID
    business_email: Optional[str] = None
    business_phone: Optional[str] = None
    business_address: Optional[str] = None
    commission_rate: Decimal
    balance: Decimal
    approved_at: Optional[datetime] = None
    updated_at: datetime


class VendorListResponse(BaseModel):
    """Public vendor list response।"""
    vendors: list[VendorPublicResponse]
    total: int


class AdminVendorListResponse(BaseModel):
    """Admin vendor list response।"""
    vendors: list[VendorDetailResponse]
    total: int

