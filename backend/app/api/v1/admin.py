"""
MyShop - Admin API Routes (v1)
================================
সব Admin endpoint RBAC (`require_roles`) দিয়ে সুরক্ষিত।
"""

import uuid
from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.db.database import get_session
from app.dependencies.auth import require_roles
from app.models.user import User
from app.schemas.admin import (
    AdminDashboardStatsResponse,
    UserRoleUpdateRequest,
    UserStatusUpdateRequest,
)
from app.schemas.user import UserResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


def get_admin_service(session: Session = Depends(get_session)) -> AdminService:
    return AdminService(session)


@router.get(
    "/dashboard",
    response_model=AdminDashboardStatsResponse,
    summary="Admin Dashboard Statistics",
)
def get_dashboard(
    current_admin: User = Depends(require_roles("admin", "superadmin")),
    service: AdminService = Depends(get_admin_service),
):
    """Platform-এর মোট users, vendors, products এবং orders সংখ্যা দেখায়।"""
    return service.get_dashboard_stats()


@router.patch(
    "/users/{user_id}/role",
    response_model=UserResponse,
    summary="User-এর Role পরিবর্তন করুন",
)
def update_user_role(
    user_id: uuid.UUID,
    data: UserRoleUpdateRequest,
    current_admin: User = Depends(require_roles("admin", "superadmin")),
    service: AdminService = Depends(get_admin_service),
):
    """User-এর role পরিবর্তন করে (Admin/SuperAdmin)।"""
    return service.update_user_role(user_id, data.role, current_admin)


@router.patch(
    "/users/{user_id}/status",
    response_model=UserResponse,
    summary="User Active/Inactive করুন",
)
def update_user_status(
    user_id: uuid.UUID,
    data: UserStatusUpdateRequest,
    current_admin: User = Depends(require_roles("admin", "superadmin")),
    service: AdminService = Depends(get_admin_service),
):
    """User account সক্রিয় বা নিষ্ক্রিয় করে (Admin/SuperAdmin)।"""
    return service.update_user_status(user_id, data.is_active, current_admin)

