"""
MyShop - Health Check Router
==============================
এই router টি application-এর health status check করে।
Production-এ load balancer এবং monitoring tools এই endpoint ব্যবহার করে।
"""

from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter()


@router.get(
    "/health",
    summary="Health Check",
    description="Application health status এবং version তথ্য দেখায়।",
    tags=["Health"],
)
async def health_check():
    """
    Application health check endpoint।

    Returns:
        - status: "healthy" যদি সব ঠিক থাকে
        - app_name: application-এর নাম
        - version: current version
        - timestamp: বর্তমান server time (UTC)
    """
    return {
        "status": "healthy",
        "app_name": "MyShop",
        "version": "1.0.0",
        "environment": "development",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "MyShop API is running successfully! 🚀",
    }


@router.get(
    "/",
    summary="API Root",
    description="API root endpoint — API information দেখায়।",
    tags=["Health"],
)
async def api_root():
    """
    API root endpoint।
    API documentation links প্রদান করে।
    """
    return {
        "message": "Welcome to MyShop API! 🛒",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "health_check": "/api/v1/health",
        "version": "1.0.0",
    }

