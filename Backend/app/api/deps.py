from typing import Annotated

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import ForbiddenError, UnauthorizedError
from app.models.user import User
from app.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_optional_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    if not credentials or credentials.scheme.lower() != "bearer":
        return None
    payload = decode_token(credentials.credentials, expected_type="access")
    user = db.get(User, payload["sub"])
    if not user or not user.is_active:
        raise UnauthorizedError("User account not found or inactive.")
    return user


def get_current_user(
    user: Annotated[User | None, Depends(get_optional_user)],
) -> User:
    if not user:
        raise UnauthorizedError("Authentication required.")
    return user


def require_admin(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    if user.role != "admin":
        raise ForbiddenError("Administrator privileges required.")
    return user


def get_guest_cart_token(
    x_guest_cart_token: Annotated[str | None, Header(alias="X-Guest-Cart-Token")] = None,
) -> str | None:
    if not x_guest_cart_token:
        return None
    token = x_guest_cart_token.strip()
    return token if len(token) >= 8 else None
