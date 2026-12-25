from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.rate_limit import limit_checkout_requests
from app.schemas.order import (
    CheckoutCreateRequest,
    CheckoutQuoteOut,
    CheckoutQuoteRequest,
    CheckoutResponse,
)
from app.services import order_service

router = APIRouter(prefix="/checkout", tags=["Checkout"])


@router.post("/quote", response_model=CheckoutQuoteOut)
def quote_checkout(
    payload: CheckoutQuoteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.get_checkout_quote(db, user=user, payload=payload)


@router.post(
    "",
    response_model=CheckoutResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_checkout_requests)],
)
def place_order(
    payload: CheckoutCreateRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.create_order_from_cart(
        db, user=user, payload=payload, idempotency_key=idempotency_key
    )
