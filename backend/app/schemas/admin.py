"""
MyShop - Admin Schemas
=======================
Admin Dashboard এবং User Role/Status management-এর জন্য Pydantic schemas।
"""

from typing import Literal
from pydantic import BaseModel


VALID_ROLES = Literal["customer", "vendor", "admin", "superadmin"]


class UserRoleUpdateRequest(BaseModel):
    """User-এর role পরিবর্তন করার request schema।"""
    role: VALID_ROLES


class UserStatusUpdateRequest(BaseModel):
    """User account active/inactive করার request schema।"""
    is_active: bool


class AdminDashboardStatsResponse(BaseModel):
    """Admin Dashboard-এর summary statistics।"""
    total_users: int
    active_users: int
    total_vendors: int
    pending_vendors: int
    total_products: int
    total_orders: int

