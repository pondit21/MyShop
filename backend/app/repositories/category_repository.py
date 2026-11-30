"""
MyShop - Category Repository (Database Access Layer)
=====================================================
All database operations for Category table.
"""

import uuid
from typing import Optional, List
from sqlmodel import Session, select
from app.models.category import Category


class CategoryRepository:
    """
    All database operations for Category table.
    Each method performs a DB operation.
    """

    def __init__(self, session: Session):
        """
        session: Comes from FastAPI dependency injection.
        A separate session is injected for each request.
        """
        self.session = session

    # ── CREATE ────────────────────────────────────────────────────────────────
    def create(self, category: Category) -> Category:
        """
        Saves a new category to the database.
        add → pending state
        commit → actually saves to PostgreSQL
        refresh → retrieves updated data (id, created_at) from DB
        """
        self.session.add(category)
        self.session.commit()
        self.session.refresh(category)
        return category

    # ── READ by ID ────────────────────────────────────────────────────────────
    def get_by_id(self, category_id: uuid.UUID) -> Optional[Category]:
        """
        Finds a category by UUID.
        Returns None if not found.
        """
        return self.session.get(Category, category_id)

    # ── READ by Slug ──────────────────────────────────────────────────────────
    def get_by_slug(self, slug: str) -> Optional[Category]:
        """
        Finds a category by slug.
        """
        statement = select(Category).where(Category.slug == slug)
        return self.session.exec(statement).first()

    # ── READ ALL ──────────────────────────────────────────────────────────────
    def get_all(
        self,
        skip: int = 0,
        limit: int = 20,
        is_active: Optional[bool] = None,
    ) -> List[Category]:
        """
        Returns list of all categories with pagination.
        skip: number of records to skip (offset)
        limit: maximum number of records to return
        is_active: if provided, filters accordingly
        """
        statement = select(Category)
        if is_active is not None:
            statement = statement.where(Category.is_active == is_active)
        statement = statement.offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    # ── UPDATE ────────────────────────────────────────────────────────────────
    def update(self, category: Category) -> Category:
        """
        Updates an existing category.
        Call this method after making changes to the category object to save.
        """
        self.session.add(category)
        self.session.commit()
        self.session.refresh(category)
        return category

    # ── DELETE ────────────────────────────────────────────────────────────────
    def delete(self, category: Category) -> None:
        """
        Deletes a category from the database.
        In production, prefer soft delete (is_active=False) over hard delete.
        """
        self.session.delete(category)
        self.session.commit()

    # ── COUNT ─────────────────────────────────────────────────────────────────
    def count(self) -> int:
        """Returns total number of categories."""
        statement = select(Category)
        return len(list(self.session.exec(statement).all()))