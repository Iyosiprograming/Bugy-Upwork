from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_guest_cart_token, get_optional_user
from app.database import get_db
from app.models.user import User
from app.schemas.cart import (
    CartCouponApplyRequest,
    CartItemAddRequest,
    CartItemUpdateRequest,
    CartOut,
)
from app.services import cart_service

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


@router.get("", response_model=CartOut)
def get_cart(
    shipping_method: str = Query(default="standard", pattern="^(standard|express)$"),
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    cart = cart_service.get_or_create_cart(
        db,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
        create=False,
    )
    return cart_service.serialize_cart(db, cart, shipping_method=shipping_method)


@router.post("/items", response_model=CartOut)
def add_item(
    payload: CartItemAddRequest,
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.add_item_to_cart(
        db,
        variant_id=payload.variant_id,
        quantity=payload.quantity,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )


@router.patch("/items/{item_id}", response_model=CartOut)
def update_item(
    item_id: str,
    payload: CartItemUpdateRequest,
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.update_cart_item(
        db,
        item_id=item_id,
        quantity=payload.quantity,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )


@router.delete("/items/{item_id}", response_model=CartOut)
def remove_item(
    item_id: str,
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.remove_cart_item(
        db,
        item_id=item_id,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )


@router.delete("", response_model=CartOut)
def clear_cart(
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.clear_cart(
        db,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )


@router.post("/coupon", response_model=CartOut)
def apply_coupon(
    payload: CartCouponApplyRequest,
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.apply_coupon_to_cart(
        db,
        code=payload.code,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )


@router.delete("/coupon", response_model=CartOut)
def remove_coupon(
    user: User | None = Depends(get_optional_user),
    guest_token: str | None = Depends(get_guest_cart_token),
    db: Session = Depends(get_db),
):
    return cart_service.remove_coupon_from_cart(
        db,
        user_id=user.id if user else None,
        guest_token=None if user else guest_token,
    )
