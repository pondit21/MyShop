"""
MyShop - User Repository (Database Access Layer)
=================================================
Repository Pattern:
  - Database-এর সাথে সরাসরি কথা বলে
  - SQL query / ORM operation এখানে থাকে
  - Service layer এটা call করে
  - API route সরাসরি DB access করে না

এই pattern ব্যবহারের সুবিধা:
  - Database logic এক জায়গায় থাকে
  - Test করা সহজ হয়
  - Database change করলে শুধু repository বদলাতে হয়
"""

import uuid
from typing import Optional
from sqlmodel import Session, select

from app.models.user import User


class UserRepository:
    """
    User table-এর সব database operation এখানে।
    প্রতিটি method একটি DB operation করে।
    """

    def __init__(self, session: Session):
        """
        session: FastAPI dependency injection থেকে আসবে।
        প্রতিটি request-এ আলাদা session inject হবে।
        """
        self.session = session

    # ── CREATE ────────────────────────────────────────────────────────────────
    def create(self, user: User) -> User:
        """
        নতুন user database-এ save করে।
        add → pending state
        commit → actually PostgreSQL-এ save হয়
        refresh → DB থেকে updated data (id, created_at) নেয়
        """
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    # ── READ by ID ────────────────────────────────────────────────────────────
    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """
        UUID দিয়ে একজন user খোঁজে।
        না পেলে None return করে।
        """
        return self.session.get(User, user_id)

    # ── READ by Email ─────────────────────────────────────────────────────────
    def get_by_email(self, email: str) -> Optional[User]:
        """
        Email দিয়ে user খোঁজে — login ও duplicate check-এ ব্যবহার হবে।
        select() → SQLModel query builder
        where()  → SQL WHERE clause
        """
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()

    # ── READ ALL ──────────────────────────────────────────────────────────────
    def get_all(self, skip: int = 0, limit: int = 20) -> list[User]:
        """
        সব user-এর list — pagination সহ।
        skip: কতটা skip করবে (offset)
        limit: সর্বোচ্চ কতটা দেবে
        """
        statement = select(User).offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    # ── UPDATE ────────────────────────────────────────────────────────────────
    def update(self, user: User) -> User:
        """
        Existing user update করে।
        user object-এ changes করে এই method call করলে save হয়।
        """
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    # ── DELETE ────────────────────────────────────────────────────────────────
    def delete(self, user: User) -> None:
        """
        User delete করে database থেকে।
        Production-এ hard delete এড়িয়ে soft delete (is_active=False) ব্যবহার করা ভালো।
        """
        self.session.delete(user)
        self.session.commit()

    # ── COUNT ─────────────────────────────────────────────────────────────────
    def count(self) -> int:
        """মোট কতজন user আছে।"""
        statement = select(User)
        return len(list(self.session.exec(statement).all()))

