"""
MyShop - Admin Service
=======================
Admin Dashboard statistics এবং User Role/Status নিয়ন্ত্রণের business logic।
"""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlmodel import Session, select

from app.models.order import Order
from app.models.product import Product
from app.models.user import User
from app.models.vendor import Vendor
from app.repositories.user_repository import UserRepository
from app.schemas.admin import AdminDashboardStatsResponse
from app.schemas.user import UserResponse


class AdminService:
    """Admin-সম্পর্কিত সব business logic এখানে।"""

    def __init__(self, session: Session):
        self.session = session
        self.user_repo = UserRepository(session)

    def get_dashboard_stats(self) -> AdminDashboardStatsResponse:
        """Database থেকে platform-এর মোট পরিসংখ্যান (counts) বের করে।"""
        total_users = self.session.exec(select(func.count()).select_from(User)).one()
        active_users = self.session.exec(
            select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
        ).one()
        total_vendors = self.session.exec(select(func.count()).select_from(Vendor)).one()
        pending_vendors = self.session.exec(
            select(func.count()).select_from(Vendor).where(Vendor.status == "pending")
        ).one()
        total_products = self.session.exec(select(func.count()).select_from(Product)).one()
        total_orders = self.session.exec(select(func.count()).select_from(Order)).one()

        return AdminDashboardStatsResponse(
            total_users=total_users,
            active_users=active_users,
            total_vendors=total_vendors,
            pending_vendors=pending_vendors,
            total_products=total_products,
            total_orders=total_orders,
        )

    def update_user_role(
        self,
        target_user_id: uuid.UUID,
        new_role: str,
        current_admin: User,
    ) -> UserResponse:
        """
        একজন user-এর role পরিবর্তন করে।
        Security rules:
          - নিজের role নিজে পরিবর্তন করা যাবে না।
          - admin বা superadmin role দিতে বা নিতে হলে অবশ্যই superadmin হতে হবে।
        """
        if target_user_id == current_admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="নিজের role নিজে পরিবর্তন করা যাবে না।",
            )

        user = self.user_repo.get_by_id(target_user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User পাওয়া যায়নি।",
            )

        privileged_roles = {"admin", "superadmin"}
        if (user.role in privileged_roles or new_role in privileged_roles) and (
            current_admin.role != "superadmin"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin বা SuperAdmin role পরিবর্তনের অনুমতি শুধু SuperAdmin-এর আছে।",
            )

        user.role = new_role
        user.updated_at = datetime.now(timezone.utc)
        updated = self.user_repo.update(user)
        return UserResponse.model_validate(updated)

    def update_user_status(
        self,
        target_user_id: uuid.UUID,
        is_active: bool,
        current_admin: User,
    ) -> UserResponse:
        """
        User account activate বা deactivate (ban/suspend) করে।
        Security rules:
          - নিজের account নিজে deactivate করা যাবে না।
          - SuperAdmin-কে শুধু অন্য SuperAdmin deactivate করতে পারবে।
        """
        if target_user_id == current_admin.id and not is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="নিজের account নিজে নিষ্ক্রিয় করা যাবে না।",
            )

        user = self.user_repo.get_by_id(target_user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User পাওয়া যায়নি।",
            )

        if user.role == "superadmin" and current_admin.role != "superadmin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="SuperAdmin-এর status পরিবর্তন করার অনুমতি আপনার নেই।",
            )

        user.is_active = is_active
        user.updated_at = datetime.now(timezone.utc)
        updated = self.user_repo.update(user)
        return UserResponse.model_validate(updated)

