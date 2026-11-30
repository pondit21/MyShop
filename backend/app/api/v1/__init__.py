# API v1 routes
from app.api.v1.categories import router as categories_router
from app.api.v1.products import router as products_router

__all__ = [
    "categories_router",
    "products_router",
]

