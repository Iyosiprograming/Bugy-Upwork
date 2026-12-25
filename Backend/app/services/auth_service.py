from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.errors import ConflictError, UnauthorizedError
from app.models.user import RefreshToken, User
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserSummary
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.services import cart_service


def _issue_tokens(db: Session, user: User) -> AuthResponse:
    settings = get_settings()
    access_token = create_access_token(user_id=user.id, email=user.email, role=user.role)
    refresh_token, expires_at = create_refresh_token(user_id=user.id)
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            expires_at=expires_at,
        )
    )
    db.flush()
    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserSummary.model_validate(user),
    )


def register_user(
    db: Session, payload: RegisterRequest, guest_cart_token: str | None = None
) -> AuthResponse:
    email = payload.email.strip().lower()
    existing = db.execute(select(User).where(User.email == email)).scalars().first()
    if existing:
        raise ConflictError("An account with this email already exists.", code="email_exists")

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip() if payload.phone else None,
        password_hash=hash_password(payload.password),
        role="customer",
        is_active=True,
    )
    db.add(user)
    db.flush()

    if guest_cart_token:
        cart_service.merge_guest_cart_into_user_cart(db, guest_cart_token, user.id)

    auth = _issue_tokens(db, user)
    db.commit()
    return auth


def login_user(
    db: Session, payload: LoginRequest, guest_cart_token: str | None = None
) -> AuthResponse:
    email = payload.email.strip().lower()
    user = db.execute(select(User).where(User.email == email)).scalars().first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password.", code="invalid_credentials")
    if not user.is_active:
        raise UnauthorizedError("This account has been deactivated.", code="account_inactive")

    if guest_cart_token:
        cart_service.merge_guest_cart_into_user_cart(db, guest_cart_token, user.id)

    auth = _issue_tokens(db, user)
    db.commit()
    return auth


def refresh_tokens(db: Session, raw_refresh_token: str) -> AuthResponse:
    payload = decode_token(raw_refresh_token, expected_type="refresh")
    token_hash = hash_token(raw_refresh_token)
    stored = (
        db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        .scalars()
        .first()
    )
    now = datetime.now(timezone.utc)
    if not stored or stored.revoked_at is not None:
        raise UnauthorizedError("Refresh token has been revoked.", code="token_revoked")
    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        raise UnauthorizedError("Refresh token has expired.", code="token_expired")

    user = db.get(User, payload["sub"])
    if not user or not user.is_active:
        raise UnauthorizedError("Account not found or inactive.", code="account_inactive")

    # Rotate refresh token
    stored.revoked_at = now
    auth = _issue_tokens(db, user)
    db.commit()
    return auth


def logout_user(db: Session, raw_refresh_token: str | None) -> None:
    if not raw_refresh_token:
        return
    token_hash = hash_token(raw_refresh_token)
    stored = (
        db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        .scalars()
        .first()
    )
    if stored and stored.revoked_at is None:
        stored.revoked_at = datetime.now(timezone.utc)
        db.commit()
