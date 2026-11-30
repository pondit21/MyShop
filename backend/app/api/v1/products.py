"""
MyShop - Product API Routes (v1)
====================================
Endpoints:
  POST   /api/v1/products        → নতুন প্রোডাক্ট তৈরি
  GET    /api/v1/products        → সব প্রোডাক্ট লিস্ট
  GET    /api/v1/products/{id}   → একক প্রোডাক্ট Details
  PUT    /api/v1/products/{id}   → প্রোডাক্ট আপডেট
  DELETE /api/v1/products/{id}   → প্রোডাক্ট ডিলিট
"""

from fastapi import APIRouter, Depends, status, Query
from sqlmodel import Session
from typing import Optional

from app.db.database import get_session
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


def get_product_service(session: Session = Depends(get_session)) -> ProductService:
    """Product Service dependency injection।"""
    return ProductService(session)


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="নতুন প্রোডাক্ট তৈরি করুন",
)
def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_product_service),
    current_user: User = Depends(require_roles("admin", "superadmin", "vendor")),
):
    """
    নতুন product তৈরি করে।
    শুধুমাত্র admin/superadmin/vendor করতে পারবেন।
    """
    return service.create_product(data)


@router.get(
    "/",
    response_model=ProductListResponse,
    summary="সব প্রোডাক্ট লিস্ট দেখুন",
)
def list_products(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    is_active: Optional[bool] = Query(default=None),
    category_id: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    service: ProductService = Depends(get_product_service),
):
    """
    সব product লিস্ট দেখায় (পাবলিক অ্যাক্সেস)।
    """
    return service.list_products(
        skip=skip,
        limit=limit,
        is_active=is_active,
        category_id=category_id,
        status=status,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="একক প্রোডাক্ট Details দেখুন",
)
def get_product(
    product_id: str,
    service: ProductService = Depends(get_product_service),
):
    """
    UUID দিয়ে একক product Details দেখায় (পাবলিক অ্যাক্সেস)।
    """
    try:
        prod_uuid = __import__("uuid").UUID(product_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct product_id (UUID format).",
        )
    return service.get_product(prod_uuid)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="প্রোডাক্ট আপডেট করুন",
)
def update_product(
    product_id: str,
    data: ProductUpdate,
    service: ProductService = Depends(get_product_service),
    current_user: User = Depends(require_roles("admin", "superadmin", "vendor")),
):
    """
    Product আপডেট করে।
    শুধুমাত্র admin/superadmin/vendor করতে পারবেন।
    """
    try:
        prod_uuid = __import__("uuid").UUID(product_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct product_id (UUID format).",
        )
    return service.update_product(prod_uuid, data)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="প্রোডাক্ট ডিলিট করুন",
)
def delete_product(
    product_id: str,
    service: ProductService = Depends(get_product_service),
    current_user: User = Depends(require_roles("admin", "superadmin")),
):
    """
    Product ডিলিট করে।
    শুধুমাত্র admin/superadmin করতে পারবেন।
    """
    try:
        prod_uuid = __import__("uuid").UUID(product_id)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide correct product_id (UUID format).",
        )
    service.delete_product(prod_uuid)