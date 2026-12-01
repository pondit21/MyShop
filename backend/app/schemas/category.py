"""
MyShop - Category Pydantic Schemas
=====================================
Request and Response schemas for Category.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class CategoryCreate(BaseModel):
    """Request schema for creating a new category."""
    name: str = Field(min_length=2, max_length=100)
    slug: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)
    icon: Optional[str] = Field(default=None, max_length=100)
    sort_order: int = Field(default=0)
    is_active: bool = Field(default=True)
    parent_id: Optional[str] = Field(default=None)  # UUID string


class CategoryUpdate(BaseModel):
    """Request schema for updating a category."""
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    slug: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    image_url: Optional[str] = Field(default=None, max_length=500)
    icon: Optional[str] = Field(default=None, max_length=100)
    sort_order: Optional[int] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)
    parent_id: Optional[str] = Field(default=None)


class CategoryResponse(BaseModel):
    """Schema for displaying category in API response."""
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    image_url: Optional[str]
    icon: Optional[str]
    sort_order: int
    is_active: bool
    parent_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CategoryListResponse(BaseModel):
    """Schema for returning multiple categories."""
    categories: list[CategoryResponse]
    total: int
