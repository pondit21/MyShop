"""
MyShop - Database Engine & Session Management
===============================================
এই file টি PostgreSQL এর সাথে SQLModel/SQLAlchemy
connection তৈরি করে এবং session manage করে।

Architecture:
  Engine  → PostgreSQL-এর সাথে সংযোগ রাখে
  Session → প্রতিটি API request-এর জন্য আলাদা DB session
"""

from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy import text
from app.core.config import settings

# ── Database Engine ────────────────────────────────────────────────────────────
# create_engine: PostgreSQL-এর সাথে connection pool তৈরি করে।
# echo=True হলে সব SQL query terminal-এ print হবে (development-এ useful)
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,          # DEBUG=True হলে SQL print হবে
    pool_pre_ping=True,           # connection valid কিনা আগে check করে
    pool_size=10,                 # connection pool-এ সর্বোচ্চ ১০টি connection
    max_overflow=20,              # extra ২০টি connection allow
)


def create_db_and_tables() -> None:
    """
    সব SQLModel table গুলো PostgreSQL-এ তৈরি করে।
    models/__init__.py থেকে সব models import হয়ে metadata-তে register হয়।
    Note: Production-এ Alembic migration ব্যবহার করব।
    """
    # সব models load করা (metadata register করার জন্য)
    import app.models  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_session():
    """
    FastAPI Dependency Injection-এর জন্য DB Session generator।

    প্রতিটি API request-এ:
      1. একটি নতুন Session খোলে
      2. Request শেষে auto-commit/rollback করে
      3. Session বন্ধ করে দেয়

    Usage in router:
      async def my_endpoint(session: Session = Depends(get_session)):
          ...
    """
    with Session(engine) as session:
        yield session


def check_db_connection() -> bool:
    """
    Database connection সঠিকভাবে কাজ করছে কিনা test করে।
    Startup event-এ ব্যবহার হবে।
    Returns True যদি সংযোগ সফল হয়।
    """
    try:
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

