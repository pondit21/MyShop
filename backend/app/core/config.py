"""
MyShop - Application Configuration
====================================
pydantic-settings ব্যবহার করে .env ফাইল থেকে
configuration লোড করা হয়।

Environment variables গুলো .env ফাইলে রাখা হয়।
কখনো secrets সরাসরি code-এ লেখা যাবে না।
"""

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path

# Project root = MyShop/ (backend/ এর উপরে)
# __file__ = backend/app/core/config.py
# parents[3] = MyShop/
BASE_DIR = Path(__file__).resolve().parents[3]
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    pydantic-settings স্বয়ংক্রিয়ভাবে .env ফাইল পড়বে।
    প্রতিটি field-এর value .env ফাইল থেকে আসবে।
    """

    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "MyShop"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Professional Multi-Vendor E-Commerce Marketplace API"
    DEBUG: bool = False

    @field_validator("DEBUG", mode="before")
    @classmethod
    def normalize_debug_mode(cls, value):
        # Accept common deployment labels from environment variables.
        if isinstance(value, str) and value.strip().lower() in {"release", "production", "prod"}:
            return False
        if isinstance(value, str) and value.strip().lower() in {"development", "dev"}:
            return True
        return value

    # ── API ───────────────────────────────────────────────────────────────────
    API_V1_PREFIX: str = "/api/v1"

    # ── Database (PostgreSQL) ─── Step 02-তে সংযুক্ত হবে ──────────────────
    DATABASE_URL: str = "postgresql+psycopg://user:password@localhost:5432/myshop"
    GEMINI_API_KEY: str | None = None

    # ── Redis ─── পরবর্তী step-এ সংযুক্ত হবে ───────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── Security ─── পরবর্তী step-এ JWT implement হবে ───────────────────────
    SECRET_KEY: str = "change-this-to-a-secure-random-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── CORS ─────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # ── pydantic-settings configuration ──────────────────────────────────────
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),    # D:\FastAPI_Practical\MyShop\.env
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Settings singleton — একবার তৈরি হলে cache-এ থাকে।
    lru_cache: প্রতিবার নতুন object তৈরি না করে cache থেকে দেয়।
    FastAPI dependency injection-এ ব্যবহার হবে।
    """
    return Settings()


# ── Global settings instance ──────────────────────────────────────────────────
settings = get_settings()

