from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.order import (
    CancelOrderRequest,
    OrderDetailOut,
    OrderSummaryOut,
    ReturnRequestCreate,
    ReturnRequestOut,
)
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("", response_model=PaginatedResponse[OrderSummaryOut])
def list_my_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.list_customer_orders(
        db, user=user, status=status_filter, page=page, page_size=page_size
    )


@router.get("/{order_id}", response_model=OrderDetailOut)
def get_order(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.get_order_detail_for_user(db, order_id=order_id, user=user)


@router.post("/{order_id}/cancel", response_model=OrderDetailOut)
def cancel_order(
    order_id: str,
    payload: CancelOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.cancel_customer_order(
        db, order_id=order_id, user=user, reason=payload.reason
    )


@router.post(
    "/{order_id}/returns",
    response_model=ReturnRequestOut,
    status_code=status.HTTP_201_CREATED,
)
def request_return(
    order_id: str,
    payload: ReturnRequestCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return order_service.create_return_request(db, order_id=order_id, user=user, payload=payload)
