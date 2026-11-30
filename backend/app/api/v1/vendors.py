"""
MyShop - Vendor API Routes (v1)
==================================
Public, Vendor Self-Service, এবং Admin Approval routes।
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.db.database import get_session
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.schemas.vendor import (
    AdminVendorListResponse,
    VendorApplyRequest,
    VendorApprovalRequest,
    VendorDetailResponse,
    VendorListResponse,
    VendorPublicResponse,
    VendorUpdateRequest,
)
from app.services.vendor_service import VendorService

router = APIRouter(prefix="/vendors", tags=["Vendors"])


def get_vendor_service(session: Session = Depends(get_session)) -> VendorService:
    return VendorService(session)


# ── Vendor Self-Service ──────────────────────────────────────────────────────
@router.post(
    "/apply",
    response_model=VendorDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Vendor হওয়ার জন্য আবেদন করুন",
)
def apply_vendor(
    data: VendorApplyRequest,
    current_user: User = Depends(get_current_user),
    service: VendorService = Depends(get_vendor_service),
):
    """Logged-in user নতুন vendor store-এর জন্য আবেদন করে (status='pending')।"""
    return service.apply_as_vendor(current_user, data)


@router.get(
    "/me",
    response_model=VendorDetailResponse,
    summary="নিজের Vendor Store দেখুন",
)
def get_my_store(
    current_user: User = Depends(get_current_user),
    service: VendorService = Depends(get_vendor_service),
):
    """Logged-in user-এর নিজের vendor store ও balance/commission দেখায়।"""
    return service.get_my_store(current_user)


@router.patch(
    "/me",
    response_model=VendorDetailResponse,
    summary="নিজের Vendor Store Update করুন",
)
def update_my_store(
    data: VendorUpdateRequest,
    current_user: User = Depends(get_current_user),
    service: VendorService = Depends(get_vendor_service),
):
    """নিজের vendor store-এর নাম, বিবরণ, ঠিকানা বা logo/banner update করে।"""
    return service.update_my_store(current_user, data)


# ── Admin Vendor Management ──────────────────────────────────────────────────
@router.get(
    "/admin/all",
    response_model=AdminVendorListResponse,
    summary="সব Vendors দেখুন (Admin Only)",
)
def admin_list_vendors(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(require_roles("admin", "superadmin")),
    service: VendorService = Depends(get_vendor_service),
):
    """Admin সব vendor (pending, approved, rejected, suspended) দেখতে পারবে।"""
    return service.admin_list_vendors(status_filter=status_filter, skip=skip, limit=limit)


@router.patch(
    "/admin/{vendor_id}/review",
    response_model=VendorDetailResponse,
    summary="Vendor Approve/Reject/Suspend করুন (Admin Only)",
)
def admin_review_vendor(
    vendor_id: uuid.UUID,
    data: VendorApprovalRequest,
    _: User = Depends(require_roles("admin", "superadmin")),
    service: VendorService = Depends(get_vendor_service),
):
    """Admin কর্তৃক vendor আবেদন approve/reject/suspend এবং commission নির্ধারণ।"""
    return service.admin_review_vendor(vendor_id, data)


# ── Public Storefront ────────────────────────────────────────────────────────
@router.get(
    "/",
    response_model=VendorListResponse,
    summary="সব Approved Stores দেখুন (Public)",
)
def list_public_stores(
    skip: int = 0,
    limit: int = 20,
    service: VendorService = Depends(get_vendor_service),
):
    """Public marketplace-এ approved vendor stores দেখায়।"""
    return service.list_public_stores(skip=skip, limit=limit)


@router.get(
    "/{store_slug}",
    response_model=VendorPublicResponse,
    summary="Store-এর বিবরণ দেখুন (Public)",
)
def get_public_store(
    store_slug: str,
    service: VendorService = Depends(get_vendor_service),
):
    """Store slug দিয়ে একটি approved store-এর তথ্য দেখায়।"""
    return service.get_public_store_by_slug(store_slug)

