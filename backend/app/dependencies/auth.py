"""
MyShop - Authentication & RBAC Dependencies
==============================================
Protected routes-এ current user বের করা এবং role check করার জন্য
FastAPI dependency functions।
"""

import uuid
from typing import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.core.config import settings
from app.core.security import decode_token
from app.db.database import get_session
from app.models.user import User
from app.repositories.user_repository import UserRepository

# Swagger UI-এর "Authorize" button এই tokenUrl ব্যবহার করে
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_PREFIX}/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:
    """
    Authorization: Bearer <token> থেকে current user বের করে।
    Token invalid, expired, বা user inactive হলে 401 Unauthorized দেয়।
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalid বা মেয়াদ শেষ হয়ে গেছে।",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise credentials_exception
        sub = payload.get("sub")
        if not sub:
            raise credentials_exception
        user_id = uuid.UUID(sub)
    except (jwt.PyJWTError, ValueError):
        raise credentials_exception

    user = UserRepository(session).get_by_id(user_id)
    if not user:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="আপনার account টি নিষ্ক্রিয় (inactive) করা হয়েছে।",
        )
    return user


def require_roles(*allowed_roles: str) -> Callable[[User], User]:
    """
    Role-Based Access Control (RBAC) dependency factory।
    উদাহরণ: Depends(require_roles("admin", "superadmin"))
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="এই কাজটি করার অনুমতি আপনার নেই।",
            )
        return current_user

    return role_checker

