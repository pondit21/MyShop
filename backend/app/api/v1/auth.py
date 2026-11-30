"""
MyShop - Authentication API Routes (v1)
==========================================
Endpoints:
  POST /api/v1/auth/register   → নতুন user registration
  POST /api/v1/auth/login      → OAuth2 form login (Swagger Authorize + clients)
  POST /api/v1/auth/login/json → JSON body login (Frontend clients)
  POST /api/v1/auth/refresh    → Access token refresh
  GET  /api/v1/auth/me         → Current logged-in user profile (Protected)
"""

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.db.database import get_session
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service(session: Session = Depends(get_session)) -> AuthService:
    """AuthService dependency injection।"""
    return AuthService(session)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="নতুন Account Register করুন",
)
def register(
    data: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
):
    """
    নতুন customer account তৈরি করে।
    - Password bcrypt দিয়ে hash হয়
    - Email unique হতে হবে
    """
    return service.register(data)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login করুন (OAuth2 Form — Swagger Authorize)",
)
def login_oauth2(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    """
    OAuth2 password flow login।
    Swagger UI-এর Authorize বাটনে username ঘরে আপনার email দিন।
    """
    return service.login(email=form_data.username, password=form_data.password)


@router.post(
    "/login/json",
    response_model=TokenResponse,
    summary="Login করুন (JSON Body)",
)
def login_json(
    data: LoginRequest,
    service: AuthService = Depends(get_auth_service),
):
    """JSON body (`email`, `password`) দিয়ে login করে JWT token দেয়।"""
    return service.login(email=data.email, password=data.password)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Access Token Refresh করুন",
)
def refresh_token(
    data: RefreshTokenRequest,
    service: AuthService = Depends(get_auth_service),
):
    """Refresh token ব্যবহার করে নতুন access ও refresh token দেয়।"""
    return service.refresh_tokens(data.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="নিজের Profile দেখুন (Protected)",
)
def get_me(current_user: User = Depends(get_current_user)):
    """
    বর্তমানে logged-in থাকা user-এর তথ্য দেখায়।
    Header-এ `Authorization: Bearer <access_token>` পাঠাতে হবে।
    """
    return UserResponse.model_validate(current_user)

