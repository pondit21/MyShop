"""
MyShop - Product Pydantic Schemas
====================================
Request and Response schemas for Product.
"""

from pydantic import BaseModel, Field, computed_field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class ProductCreate(BaseModel):
    """Request schema for creating a new product."""
    name: str = Field(min_length=2, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None)
    short_description: Optional[str] = Field(default=None, max_length=500)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Decimal = Field(gt=0)
    sale_price: Optional[Decimal] = Field(default=None, gt=0)
    cost_price: Optional[Decimal] = Field(default=None, gt=0)
    stock_quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    category_id: Optional[str] = Field(default=None)  # UUID string
    vendor_id: str  # UUID string - required
    image_url: Optional[str] = Field(default=None, max_length=500)
    status: str = Field(default="draft", max_length=20)
    is_featured: bool = Field(default=False)
    is_digital: bool = Field(default=False)
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    tags: Optional[str] = Field(default=None, max_length=500)
    is_active: bool = Field(default=True)


class ProductUpdate(BaseModel):
    """Request schema for updating a product."""
    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None)
    short_description: Optional[str] = Field(default=None, max_length=500)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Optional[Decimal] = Field(default=None, gt=0)
    sale_price: Optional[Decimal] = Field(default=None, gt=0)
    cost_price: Optional[Decimal] = Field(default=None, gt=0)
    stock_quantity: Optional[int] = Field(default=None, ge=0)
    low_stock_threshold: Optional[int] = Field(default=None, ge=0)
    category_id: Optional[str] = Field(default=None)
    vendor_id: Optional[str] = Field(default=None)
    image_url: Optional[str] = Field(default=None, max_length=500)
    status: Optional[str] = Field(default=None, max_length=20)
    is_featured: Optional[bool] = Field(default=None)
    is_digital: Optional[bool] = Field(default=None)
    meta_title: Optional[str] = Field(default=None, max_length=255)
    meta_description: Optional[str] = Field(default=None, max_length=500)
    tags: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = Field(default=None)


class ProductResponse(BaseModel):
    """Schema for displaying product in API response."""
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    short_description: Optional[str]
    sku: Optional[str]
    price: float
    sale_price: Optional[float]
    cost_price: Optional[float]
    stock_quantity: int
    low_stock_threshold: int
    category_id: Optional[UUID]
    vendor_id: UUID
    image_url: Optional[str] = None
    status: str
    is_featured: bool
    is_digital: bool
    meta_title: Optional[str]
    meta_description: Optional[str]
    tags: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @computed_field
    @property
    def is_active(self) -> bool:
        return self.status == "active"


class ProductListResponse(BaseModel):
    """Schema for returning multiple products."""
    products: list[ProductResponse]
    total: int
