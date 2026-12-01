"""
MyShop - Product Service
=============================
Product business logic.
"""

import uuid
from typing import Optional
from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)


class ProductService:
    """Product business logic।"""

    def __init__(self, session: Session):
        self.repo = ProductRepository(session)

    def _generate_slug(self, name: str) -> str:
        """নাম থেকে slug তৈরি করে।"""
        import re
        slug = name.lower().strip()
        slug = re.sub(r"[^a-z0-9\s-]", "", slug)
        slug = re.sub(r"[\s-]+", "-", slug)
        return slug

    def create_product(self, data: ProductCreate) -> ProductResponse:
        """
        নতুন প্রোডাক্ট তৈরি করে।
        vendor_id প্রয়োজন (UUID string)।
        Slug খালি থাকলে নাম থেকে auto-generated হবে।
        """
        # Slug যাচাই
        slug = data.slug or self._generate_slug(data.name)
        existing = self.repo.get_by_slug(slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"This slug '{slug}' is already in use.",
            )

        # vendor_id কনভার্ট
        try:
            vendor_uuid = uuid.UUID(data.vendor_id)
        except (ValueError, AttributeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="vendor_id must be a valid UUID.",
            )

        # category_id কনভার্ট (যদি দেওয়া থাকে)
        category_uuid = None
        if data.category_id:
            try:
                category_uuid = uuid.UUID(data.category_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="category_id must be a valid UUID.",
                )

        product_status = data.status
        if "is_active" in data.model_fields_set and "status" not in data.model_fields_set:
            product_status = "active" if data.is_active else "inactive"

        product = Product(
            name=data.name,
            slug=slug,
            description=data.description,
            short_description=data.short_description,
            sku=data.sku,
            price=data.price,
            sale_price=data.sale_price,
            cost_price=data.cost_price,
            stock_quantity=data.stock_quantity,
            low_stock_threshold=data.low_stock_threshold,
            category_id=category_uuid,
            vendor_id=vendor_uuid,
            status=product_status,
            is_featured=data.is_featured,
            is_digital=data.is_digital,
            meta_title=data.meta_title,
            meta_description=data.meta_description,
            tags=data.tags,
        )
        saved = self.repo.create(product)
        return ProductResponse.model_validate(saved)

    def get_product(self, product_id: uuid.UUID) -> ProductResponse:
        """একক প্রোডাক্ট Details দেখায়।"""
        product = self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        return ProductResponse.model_validate(product)

    def get_product_by_slug(self, slug: str) -> ProductResponse:
        """Slug দিয়ে প্রোডাক্ট Details দেখায়।"""
        product = self.repo.get_by_slug(slug)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        return ProductResponse.model_validate(product)

    def list_products(
        self,
        skip: int = 0,
        limit: int = 20,
        is_active: Optional[bool] = None,
        category_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> ProductListResponse:
        """সব প্রোডাক্ট লিস্ট দেয় pagination সহ।"""
        cat_uuid = None
        if category_id:
            try:
                cat_uuid = uuid.UUID(category_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="category_id must be a valid UUID.",
                )

        products = self.repo.get_all(
            skip=skip,
            limit=limit,
            is_active=is_active,
            category_id=cat_uuid,
            status=status,
        )
        total = self.repo.count()
        return ProductListResponse(
            products=[ProductResponse.model_validate(p) for p in products],
            total=total,
        )

    def list_vendor_products(self, vendor_id: uuid.UUID) -> ProductListResponse:
        products = self.repo.get_all_for_vendor(vendor_id)
        return ProductListResponse(
            products=[ProductResponse.model_validate(product) for product in products],
            total=len(products),
        )

    def update_product(
        self,
        product_id: uuid.UUID,
        data: ProductUpdate,
    ) -> ProductResponse:
        """প্রোডাক্ট আপডেট করে।"""
        product = self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        update_data = data.model_dump(exclude_unset=True)
        is_active = update_data.pop("is_active", None)
        if is_active is not None and "status" not in update_data:
            update_data["status"] = "active" if is_active else "inactive"

        # Slug unique check
        if "slug" in update_data and update_data["slug"]:
            slug = update_data["slug"]
            existing = self.repo.get_by_slug(slug)
            if existing and existing.id != product_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"This slug '{slug}' is already in use.",
                )
        elif "name" in update_data and update_data["name"] and "slug" not in update_data:
            slug = self._generate_slug(update_data["name"])
            existing = self.repo.get_by_slug(slug)
            if existing and existing.id != product_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"This slug '{slug}' is already in use.",
                )
            update_data["slug"] = slug

        # vendor_id কনভার্ট
        if "vendor_id" in update_data and update_data["vendor_id"]:
            try:
                update_data["vendor_id"] = uuid.UUID(update_data["vendor_id"])
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="vendor_id must be a valid UUID.",
                )

        # category_id কনভার্ট
        if "category_id" in update_data and update_data["category_id"]:
            try:
                update_data["category_id"] = uuid.UUID(update_data["category_id"])
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="category_id must be a valid UUID.",
                )

        for key, value in update_data.items():
            setattr(product, key, value)

        saved = self.repo.update(product)
        return ProductResponse.model_validate(saved)

    def delete_product(self, product_id: uuid.UUID) -> None:
        """প্রোডাক্ট ডিলিট করে।"""
        product = self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        self.repo.delete(product)
