"""
MyShop - Category API Routes (v1)
====================================
Endpoints:
  POST   /api/v1/categories        → নতুন ক্যাটাগরি তৈরি
  GET    /api/v1/categories        → সব ক্যাটাগরি লিস্ট
  GET    /api/v1/categories/{id}   → একক ক্যাটাগরি Details
  PUT    /api/v1/categories/{id}   → ক্যাটাগরি আপডেট
  DELETE /api/v1/categories/{id}   → ক্যাটাগরি ডিলিট
"""

from fastapi import APIRouter, Depends, status, Query
from sqlmodel import Session
from typing import Optional

from app.db.database import get_session
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
)
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_category_service(session: Session = Depends(get_session)) -> CategoryService:
    """Category Service dependency injection।"""
    return CategoryService(session)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="নতুন ক্যাটাগরি তৈরি করুন",
)
def create_category(
    data: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(require_roles("admin", "superadmin")),
):
    """
    নতুন category তৈরি করে।
    শুধুমাত্র admin/superadmin করতে পারবেন।
    """
    return service.create_category(data)


@router.get(
    "/",
    response_model=CategoryListResponse,
    summary="সব ক্যাটাগরি লিস্ট দেখুন",
)
def list_categories(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    is_active: Optional[bool] = Query(default=None),
    service: CategoryService = Depends(get_category_service),
):
    """
    সব category লিস্ট দেখায় (পাবলিক অ্যাক্সেস)।
    """
    return service.list_categories(skip=skip, limit=limit, is_active=is_active)


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="একক ক্যাটাগরি Details দেখুন",
)
def get_category(
    category_id: str,
    service: CategoryService = Depends(get_category_service),
):
    """
    UUID দিয়ে একক category Details দেখায় (পাবলিক অ্যাক্সেস)।
    """
    try:
        cat_uuid = __import__("uuid").UUID(category_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct category_id (UUID format).",
        )
    return service.get_category(cat_uuid)


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="ক্যাটাগরি আপডেট করুন",
)
def update_category(
    category_id: str,
    data: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(require_roles("admin", "superadmin")),
):
    """
    Kategorie আপডেট করে।
    শুধুমাত্র admin/superadmin করতে পারবেন।
    """
    try:
        cat_uuid = __import__("uuid").UUID(category_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct category_id (UUID format).",
        )
    return service.update_category(cat_uuid, data)


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="ক্যাটাগরি ডিলিট করুন",
)
def delete_category(
    category_id: str,
    service: CategoryService = Depends(get_category_service),
    current_user: User = Depends(require_roles("admin", "superadmin")),
):
    """
    Kategorie ডিলিট করে।
    শুধুমাত্র admin/superadmin করতে পারবেন।
    """
    try:
        cat_uuid = __import__("uuid").UUID(category_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct category_id (UUID format).",
        )
    service.delete_category(cat_uuid)