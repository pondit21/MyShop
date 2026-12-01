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

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session
from typing import Optional

from app.db.database import get_session
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User
from app.repositories.vendor_repository import VendorRepository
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


def get_approved_vendor(current_user: User, session: Session):
    vendor = VendorRepository(session).get_by_user_id(current_user.id)
    if not vendor or vendor.status != "approved":
        raise HTTPException(status_code=403, detail="An approved vendor account is required.")
    return vendor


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
    session: Session = Depends(get_session),
):
    """
    নতুন product তৈরি করে।
    শুধুমাত্র admin/superadmin/vendor করতে পারবেন।
    """
    if current_user.role == "vendor":
        vendor = get_approved_vendor(current_user, session)
        data = data.model_copy(update={"vendor_id": str(vendor.id), "status": "active"})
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
    "/vendor/me",
    response_model=ProductListResponse,
    summary="List products owned by the signed-in vendor",
)
def list_my_products(
    current_user: User = Depends(require_roles("vendor")),
    service: ProductService = Depends(get_product_service),
    session: Session = Depends(get_session),
):
    vendor = get_approved_vendor(current_user, session)
    return service.list_vendor_products(vendor.id)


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
    session: Session = Depends(get_session),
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
    if current_user.role == "vendor":
        vendor = get_approved_vendor(current_user, session)
        product = service.repo.get_by_id(prod_uuid)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        if product.vendor_id != vendor.id:
            raise HTTPException(status_code=403, detail="You can only update your own products.")
        if data.vendor_id and data.vendor_id != str(vendor.id):
            raise HTTPException(status_code=403, detail="A product cannot be transferred to another vendor.")
    return service.update_product(prod_uuid, data)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="প্রোডাক্ট ডিলিট করুন",
)
def delete_product(
    product_id: str,
    service: ProductService = Depends(get_product_service),
    current_user: User = Depends(require_roles("admin", "superadmin", "vendor")),
    session: Session = Depends(get_session),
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
    if current_user.role == "vendor":
        vendor = get_approved_vendor(current_user, session)
        product = service.repo.get_by_id(prod_uuid)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        if product.vendor_id != vendor.id:
            raise HTTPException(status_code=403, detail="You can only delete your own products.")
    service.delete_product(prod_uuid)
