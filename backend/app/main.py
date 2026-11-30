"""
MyShop - FastAPI Application Entry Point
==========================================
এই file টি পুরো FastAPI application initialize করে।

main.py এর কাজ:
  1. FastAPI app তৈরি করা
  2. Middleware সংযুক্ত করা
  3. Routes (API endpoints) register করা
  4. Startup / shutdown events handle করা
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.health import router as health_router
from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.admin import router as admin_router
from app.api.v1.vendors import router as vendors_router
from app.api.v1.categories import router as categories_router
from app.api.v1.products import router as products_router
from app.db.database import check_db_connection, create_db_and_tables

# ── FastAPI Application Instance ──────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs",        # Swagger UI: http://127.0.0.1:8000/docs
    redoc_url="/redoc",      # ReDoc UI:   http://127.0.0.1:8000/redoc
    openapi_url="/openapi.json",
    contact={
        "name": "MyShop Development Team",
        "email": "dev@myshop.com",
    },
    license_info={
        "name": "MIT License",
    },
)

# ── CORS Middleware ───────────────────────────────────────────────────────────
# CORS: Cross-Origin Resource Sharing
# Frontend (React) যেন backend API access করতে পারে সেজন্য।
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # কোন origin থেকে request আসতে পারবে
    allow_credentials=True,                   # cookies/auth headers allow
    allow_methods=["*"],                      # GET, POST, PUT, DELETE, PATCH, OPTIONS
    allow_headers=["*"],                      # সব headers allow
)

# ── API Routers ───────────────────────────────────────────────────────────────
# Health check router — /api/v1/health এবং /api/v1/
app.include_router(
    health_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1
)

# Auth router — /api/v1/auth
app.include_router(
    auth_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/auth
)

# Users router — /api/v1/users
app.include_router(
    users_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/users
)

# Admin router — /api/v1/admin
app.include_router(
    admin_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/admin
)

# Vendors router — /api/v1/vendors
app.include_router(
    vendors_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/vendors
)

# Categories router — /api/v1/categories
app.include_router(
    categories_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/categories
)

# Products router — /api/v1/products
app.include_router(
    products_router,
    prefix=settings.API_V1_PREFIX,  # /api/v1/products
)

# Root redirect → API information
@app.get("/", include_in_schema=False)
async def root():
    """
    Root endpoint — সরাসরি / path-এ গেলে API info দেখাবে।
    include_in_schema=False: Swagger-এ দেখাবে না।
    """
    return {
        "message": "Welcome to MyShop! 🛒",
        "api_v1": "/api/v1/",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/v1/health",
    }


# ── Application Lifecycle Events ──────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    """
    Application startup-এ যা যা করতে হবে।
    """
    print("=" * 60)
    print(f"🚀  {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    print(f"📖  Swagger UI  : http://127.0.0.1:8000/docs")
    print(f"📖  ReDoc       : http://127.0.0.1:8000/redoc")
    print(f"❤️   Health Check: http://127.0.0.1:8000/api/v1/health")

    # ── Database connection check ──────────────────────────────
    if check_db_connection():
        print("🗄️   Database    : ✅ Connected to PostgreSQL")
        # Users table তৈরি করো (যদি না থাকে)
        create_db_and_tables()
        print("📋  Tables      : ✅ users table ready")
    else:
        print("🗄️   Database    : ❌ Connection FAILED — check .env DATABASE_URL")

    print("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown-এ cleanup কাজ।
    পরবর্তী steps-এ: database connection close, Redis disconnect।
    """
    print(f"👋  {settings.APP_NAME} shutting down...")

