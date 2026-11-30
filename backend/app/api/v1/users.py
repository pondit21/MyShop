"""
MyShop - User API Routes (v1)
================================
API Routes = HTTP endpoints।
Route এর কাজ:
  - HTTP request receive করে
  - Input validate করে (Pydantic schema)
  - Service call করে
  - Response return করে

Route নিজে কোনো business logic বা DB operation করে না।
পাতলা (thin) route — মোটা (thick) service।
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.db.database import get_session
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    """
    Dependency Injection:
    FastAPI স্বয়ংক্রিয়ভাবে session inject করবে।
    তারপর UserService তৈরি করে দেবে।
    """
    return UserService(session)


# ── POST /api/v1/users ────────────────────────────────────────────────────────
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="নতুন User তৈরি করুন (Admin Only)",
)
def create_user(
    data: UserCreate,
    current_admin: User = Depends(require_roles("admin", "superadmin")),
    service: UserService = Depends(get_user_service),
):
    """
    Admin সরাসরি যেকোনো role-সহ নতুন user তৈরি করতে পারে।
    """
    if data.role in {"admin", "superadmin"} and current_admin.role != "superadmin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin বা SuperAdmin তৈরি করতে হলে SuperAdmin হতে হবে।",
        )
    return service.create_user(data)


# ── GET /api/v1/users ─────────────────────────────────────────────────────────
@router.get(
    "/",
    response_model=UserListResponse,
    summary="সব Users দেখুন (Admin Only)",
)
def get_all_users(
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(require_roles("admin", "superadmin")),
    service: UserService = Depends(get_user_service),
):
    """সব users-এর list (শুধু Admin/SuperAdmin দেখতে পারবে)।"""
    return service.get_all_users(skip=skip, limit=limit)


# ── GET /api/v1/users/{user_id} ───────────────────────────────────────────────
@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="একজন User দেখুন (Self বা Admin)",
)
def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    IDOR Protection: শুধু নিজের তথ্য অথবা Admin/SuperAdmin দেখতে পারবে।
    """
    if current_user.id != user_id and current_user.role not in {"admin", "superadmin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="অন্যের profile দেখার অনুমতি আপনার নেই।",
        )
    return service.get_user(user_id)


# ── PATCH /api/v1/users/{user_id} ────────────────────────────────────────────
@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="User Update করুন (Self বা Admin)",
)
def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    """
    IDOR Protection: নিজের তথ্য অথবা Admin/SuperAdmin update করতে পারবে।
    সাধারণ user নিজে is_active পরিবর্তন করতে পারবে না।
    """
    is_admin = current_user.role in {"admin", "superadmin"}
    if current_user.id != user_id and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="অন্যের profile update করার অনুমতি আপনার নেই।",
        )
    if not is_admin and data.is_active is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="is_active পরিবর্তনের অনুমতি আপনার নেই।",
        )
    return service.update_user(user_id, data)


# ── DELETE /api/v1/users/{user_id} ───────────────────────────────────────────
@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="User Delete করুন (SuperAdmin Only)",
)
def delete_user(
    user_id: uuid.UUID,
    current_admin: User = Depends(require_roles("superadmin")),
    service: UserService = Depends(get_user_service),
):
    """শুধু SuperAdmin user delete করতে পারবে (নিজেকে delete করা যাবে না)।"""
    if current_admin.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="নিজের account delete করা যাবে না।",
        )
    return service.delete_user(user_id)

