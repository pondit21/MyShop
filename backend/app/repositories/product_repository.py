"""
MyShop - Product Repository (Database Access Layer)
=====================================================
All database operations for Product table.
"""

import uuid
from typing import Optional, List
from sqlmodel import Session, select
from app.models.product import Product


class ProductRepository:
    """
    All database operations for Product table.
    Each method performs a DB operation.
    """

    def __init__(self, session: Session):
        """
        session: Comes from FastAPI dependency injection.
        A separate session is injected for each request.
        """
        self.session = session

    # ── CREATE ────────────────────────────────────────────────────────────────
    def create(self, product: Product) -> Product:
        """
        Saves a new product to the database.
        add → pending state
        commit → actually saves to PostgreSQL
        refresh → retrieves updated data (id, created_at) from DB
        """
        self.session.add(product)
        self.session.commit()
        self.session.refresh(product)
        return product

    # ── READ by ID ────────────────────────────────────────────────────────────
    def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        """
        Finds a product by UUID.
        Returns None if not found.
        """
        return self.session.get(Product, product_id)

    # ── READ by Slug ──────────────────────────────────────────────────────────
    def get_by_slug(self, slug: str) -> Optional[Product]:
        """
        Finds a product by slug.
        """
        statement = select(Product).where(Product.slug == slug)
        return self.session.exec(statement).first()

    # ── READ ALL ──────────────────────────────────────────────────────────────
    def get_all(
        self,
        skip: int = 0,
        limit: int = 20,
        is_active: Optional[bool] = None,
        category_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
    ) -> List[Product]:
        """
        Returns list of all products with pagination.
        skip: number of records to skip (offset)
        limit: maximum number of records to return
        is_active: if provided, filters accordingly
        category_id: if provided, returns only products of that category
        status: if provided, returns only products of that status
        """
        statement = select(Product)
        if is_active is True:
            statement = statement.where(Product.status == "active")
        elif is_active is False:
            statement = statement.where(Product.status != "active")
        if category_id is not None:
            statement = statement.where(Product.category_id == category_id)
        if status is not None:
            statement = statement.where(Product.status == status)
        statement = statement.offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def get_all_for_vendor(self, vendor_id: uuid.UUID) -> List[Product]:
        statement = select(Product).where(Product.vendor_id == vendor_id).order_by(Product.created_at.desc())
        return list(self.session.exec(statement).all())

    # ── UPDATE ────────────────────────────────────────────────────────────────
    def update(self, product: Product) -> Product:
        """
        Updates an existing product.
        Call this method after making changes to the product object to save.
        """
        self.session.add(product)
        self.session.commit()
        self.session.refresh(product)
        return product

    # ── DELETE ────────────────────────────────────────────────────────────────
    def delete(self, product: Product) -> None:
        """
        Deletes a product from the database.
        In production, prefer soft delete (is_active=False) over hard delete.
        """
        self.session.delete(product)
        self.session.commit()

    # ── COUNT ─────────────────────────────────────────────────────────────────
    def count(self) -> int:
        """Returns total number of products."""
        statement = select(Product)
        return len(list(self.session.exec(statement).all()))
