"""
MyShop - Category Service
=============================
Category business logic.
"""

import uuid
from typing import Optional
from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
)


class CategoryService:
    """Category business logic."""

    def __init__(self, session: Session):
        self.repo = CategoryRepository(session)

    def _generate_slug(self, name: str) -> str:
        """নাম থেকে slug তৈরি করে (স erklärte ছোট হাতের অক্ষর, হাইফেন)।"""
        import re
        slug = name.lower().strip()
        slug = re.sub(r"[^a-z0-9\s-]", "", slug)
        slug = re.sub(r"[\s-]+", "-", slug)
        return slug

    def create_category(self, data: CategoryCreate) -> CategoryResponse:
        """
        Creates a new category.
        Slug will be auto-generated from name if empty.
        """
        # Slug validation
        slug = data.slug or self._generate_slug(data.name)
        existing = self.repo.get_by_slug(slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"This slug '{slug}' is already in use.",
            )

        # parent_id string → UUID
        parent_id = None
        if data.parent_id:
            try:
                parent_id = uuid.UUID(data.parent_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="parent_id must be a valid UUID.",
                )

        category = Category(
            name=data.name,
            slug=slug,
            description=data.description,
            image_url=data.image_url,
            icon=data.icon,
            sort_order=data.sort_order,
            is_active=data.is_active,
            parent_id=parent_id,
        )
        saved = self.repo.create(category)
        return CategoryResponse.model_validate(saved)

    def get_category(self, category_id: uuid.UUID) -> CategoryResponse:
        """একক ক্যাটাগরি Details দেখায়।"""
        category = self.repo.get_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
        return CategoryResponse.model_validate(category)

    def get_category_by_slug(self, slug: str) -> CategoryResponse:
        """Slug দিয়ে ক্যাটাগরি Details দেখায়।"""
        category = self.repo.get_by_slug(slug)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
        return CategoryResponse.model_validate(category)

    def list_categories(
        self,
        skip: int = 0,
        limit: int = 20,
        is_active: Optional[bool] = None,
    ) -> CategoryListResponse:
        """সব ক্যাটাগরি লিস্ট দেয় pagination সহ।"""
        categories = self.repo.get_all(skip=skip, limit=limit, is_active=is_active)
        total = self.repo.count()
        return CategoryListResponse(
            categories=[CategoryResponse.model_validate(c) for c in categories],
            total=total,
        )

    def update_category(
        self,
        category_id: uuid.UUID,
        data: CategoryUpdate,
    ) -> CategoryResponse:
        """ক্যাটাগরি আপডেট করে।"""
        category = self.repo.get_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        update_data = data.model_dump(exclude_unset=True)

        # Unique check if slug changes
        if "slug" in update_data and update_data["slug"]:
            slug = update_data["slug"]
            existing = self.repo.get_by_slug(slug)
            if existing and existing.id != category_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"This slug '{slug}' is already in use.",
                )
        elif "name" in update_data and update_data["name"] and "slug" not in update_data:
            # নাম zmienে গেলে slug auto-update (যদি slug সরাসরি না দেওয়া হয়)
            slug = self._generate_slug(update_data["name"])
            existing = self.repo.get_by_slug(slug)
            if existing and existing.id != category_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"This slug '{slug}' is already in use.",
                )
            update_data["slug"] = slug

        # parent_id string → UUID
        if "parent_id" in update_data and update_data["parent_id"]:
            try:
                update_data["parent_id"] = uuid.UUID(update_data["parent_id"])
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="parent_id must be a valid UUID.",
                )

        for key, value in update_data.items():
            setattr(category, key, value)

        saved = self.repo.update(category)
        return CategoryResponse.model_validate(saved)

    def delete_category(self, category_id: uuid.UUID) -> None:
        """ক্যাটাগরি ডিলিট করে।"""
        category = self.repo.get_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
        self.repo.delete(category)