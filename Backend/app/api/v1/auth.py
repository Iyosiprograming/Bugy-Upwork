from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_guest_cart_token
from app.database import get_db
from app.models.user import User
from app.rate_limit import limit_auth_requests
from app.schemas.auth import (
    AuthResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    UserSummary,
)
from app.schemas.common import MessageResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_auth_requests)],
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    guest_cart_token: str | None = Depends(get_guest_cart_token),
):
    return auth_service.register_user(db, payload, guest_cart_token=guest_cart_token)


@router.post(
    "/login",
    response_model=AuthResponse,
    dependencies=[Depends(limit_auth_requests)],
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
    guest_cart_token: str | None = Depends(get_guest_cart_token),
):
    return auth_service.login_user(db, payload, guest_cart_token=guest_cart_token)


@router.post("/refresh", response_model=AuthResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    return auth_service.refresh_tokens(db, payload.refresh_token)


@router.post("/logout", response_model=MessageResponse)
def logout(payload: LogoutRequest, db: Session = Depends(get_db)):
    auth_service.logout_user(db, payload.refresh_token)
    return MessageResponse(message="Signed out successfully.")


@router.get("/me", response_model=UserSummary)
def me(current_user: User = Depends(get_current_user)):
    return UserSummary.model_validate(current_user)
