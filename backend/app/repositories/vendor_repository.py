"""
MyShop - Vendor Repository
===========================
vendors table-এর সব database query এবং CRUD operation।
"""

import uuid
from typing import Optional
from sqlalchemy import func
from sqlmodel import Session, select

from app.models.vendor import Vendor


class VendorRepository:
    """Vendor data access layer."""

    def __init__(self, session: Session):
        self.session = session

    def create(self, vendor: Vendor) -> Vendor:
        self.session.add(vendor)
        self.session.commit()
        self.session.refresh(vendor)
        return vendor

    def get_by_id(self, vendor_id: uuid.UUID) -> Optional[Vendor]:
        return self.session.get(Vendor, vendor_id)

    def get_by_user_id(self, user_id: uuid.UUID) -> Optional[Vendor]:
        statement = select(Vendor).where(Vendor.user_id == user_id)
        return self.session.exec(statement).first()

    def get_by_slug(self, store_slug: str) -> Optional[Vendor]:
        statement = select(Vendor).where(Vendor.store_slug == store_slug)
        return self.session.exec(statement).first()

    def get_all(
        self,
        status_filter: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Vendor], int]:
        statement = select(Vendor)
        count_stmt = select(func.count()).select_from(Vendor)

        if status_filter:
            statement = statement.where(Vendor.status == status_filter)
            count_stmt = count_stmt.where(Vendor.status == status_filter)

        total = self.session.exec(count_stmt).one()
        vendors = list(self.session.exec(statement.offset(skip).limit(limit)).all())
        return vendors, total

    def update(self, vendor: Vendor) -> Vendor:
        self.session.add(vendor)
        self.session.commit()
        self.session.refresh(vendor)
        return vendor

