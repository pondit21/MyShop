"""
MyShop - Vendor Service
========================
Vendor আবেদন, Store profile update, এবং Admin approval-এর business logic।
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.user import User
from app.models.vendor import Vendor
from app.repositories.user_repository import UserRepository
from app.repositories.vendor_repository import VendorRepository
from app.schemas.vendor import (
    AdminVendorListResponse,
    VendorApplyRequest,
    VendorApprovalRequest,
    VendorDetailResponse,
    VendorListResponse,
    VendorPublicResponse,
    VendorUpdateRequest,
)
from app.utils.slug import slugify


class VendorService:
    """Vendor-সম্পর্কিত সব business logic এখানে।"""

    def __init__(self, session: Session):
        self.session = session
        self.repo = VendorRepository(session)
        self.user_repo = UserRepository(session)

    def _generate_unique_slug(self, store_name: str, exclude_vendor_id: Optional[uuid.UUID] = None) -> str:
        """Store name থেকে unique URL slug তৈরি করে।"""
        base_slug = slugify(store_name)
        candidate = base_slug
        counter = 1
        while True:
            existing = self.repo.get_by_slug(candidate)
            if not existing or (exclude_vendor_id and existing.id == exclude_vendor_id):
                return candidate
            counter += 1
            candidate = f"{base_slug}-{counter}"

    def apply_as_vendor(self, current_user: User, data: VendorApplyRequest) -> VendorDetailResponse:
        """
        একজন logged-in user নতুন vendor store খোলার আবেদন করে।
        প্রাথমিকভাবে status='pending' থাকবে; Admin approve করলে role='vendor' হবে।
        """
        existing = self.repo.get_by_user_id(current_user.id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="আপনার ইতিমধ্যে একটি vendor আবেদন বা store রয়েছে।",
            )

        store_slug = self._generate_unique_slug(data.store_name)
        vendor = Vendor(
            user_id=current_user.id,
            store_name=data.store_name.strip(),
            store_slug=store_slug,
            description=data.description,
            business_email=data.business_email or current_user.email,
            business_phone=data.business_phone or current_user.phone,
            business_address=data.business_address,
            status="pending",
        )
        saved = self.repo.create(vendor)
        return VendorDetailResponse.model_validate(saved)

    def get_my_store(self, current_user: User) -> VendorDetailResponse:
        """Logged-in user-এর নিজের vendor store তথ্য দেখায়।"""
        vendor = self.repo.get_by_user_id(current_user.id)
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="আপনার কোনো vendor store পাওয়া যায়নি।",
            )
        return VendorDetailResponse.model_validate(vendor)

    def update_my_store(
        self,
        current_user: User,
        data: VendorUpdateRequest,
    ) -> VendorDetailResponse:
        """Vendor শুধু নিজের store-এর তথ্য update করতে পারবে (IDOR-safe)।"""
        vendor = self.repo.get_by_user_id(current_user.id)
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="আপনার কোনো vendor store পাওয়া যায়নি।",
            )

        update_data = data.model_dump(exclude_unset=True)
        if "store_name" in update_data and update_data["store_name"]:
            update_data["store_name"] = update_data["store_name"].strip()
            vendor.store_slug = self._generate_unique_slug(
                update_data["store_name"],
                exclude_vendor_id=vendor.id,
            )

        for field, value in update_data.items():
            setattr(vendor, field, value)

        vendor.updated_at = datetime.now(timezone.utc)
        updated = self.repo.update(vendor)
        return VendorDetailResponse.model_validate(updated)

    def list_public_stores(self, skip: int = 0, limit: int = 20) -> VendorListResponse:
        """Public marketplace-এ শুধু approved store গুলো দেখায়।"""
        vendors, total = self.repo.get_all(status_filter="approved", skip=skip, limit=limit)
        return VendorListResponse(
            vendors=[VendorPublicResponse.model_validate(v) for v in vendors],
            total=total,
        )

    def get_public_store_by_slug(self, store_slug: str) -> VendorPublicResponse:
        """Slug দিয়ে একটি approved store দেখায়।"""
        vendor = self.repo.get_by_slug(store_slug)
        if not vendor or vendor.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Store পাওয়া যায়নি।",
            )
        return VendorPublicResponse.model_validate(vendor)

    def admin_list_vendors(
        self,
        status_filter: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> AdminVendorListResponse:
        """Admin সব vendor দেখতে পারবে (status অনুযায়ী filter সহ)।"""
        vendors, total = self.repo.get_all(status_filter=status_filter, skip=skip, limit=limit)
        return AdminVendorListResponse(
            vendors=[VendorDetailResponse.model_validate(v) for v in vendors],
            total=total,
        )

    def admin_review_vendor(
        self,
        vendor_id: uuid.UUID,
        data: VendorApprovalRequest,
    ) -> VendorDetailResponse:
        """
        Admin কর্তৃক vendor approve, reject বা suspend করে।
        Approved হলে সংশ্লিষ্ট user-এর role স্বয়ংক্রিয়ভাবে 'vendor' হয়।
        """
        vendor = self.repo.get_by_id(vendor_id)
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor পাওয়া যায়নি।",
            )

        now = datetime.now(timezone.utc)
        vendor.status = data.status
        vendor.updated_at = now
        if data.commission_rate is not None:
            vendor.commission_rate = data.commission_rate

        owner = self.user_repo.get_by_id(vendor.user_id)
        if data.status == "approved":
            vendor.approved_at = now
            if owner and owner.role == "customer":
                owner.role = "vendor"
                owner.updated_at = now
                self.session.add(owner)
        elif data.status in {"rejected", "suspended"}:
            if owner and owner.role == "vendor":
                owner.role = "customer"
                owner.updated_at = now
                self.session.add(owner)

        self.session.add(vendor)
        self.session.commit()
        self.session.refresh(vendor)
        return VendorDetailResponse.model_validate(vendor)

