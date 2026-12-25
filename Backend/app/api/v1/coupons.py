from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.database import get_db
from app.models.user import User
from app.schemas.coupon import CouponValidateOut, CouponValidateRequest
from app.services import coupon_service

router = APIRouter(prefix="/coupons", tags=["Coupons"])


@router.post("/validate", response_model=CouponValidateOut)
def validate_coupon(
    payload: CouponValidateRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    result = coupon_service.evaluate_coupon(
        db,
        code=payload.code,
        subtotal_cents=payload.subtotal_cents,
        shipping_cents=payload.shipping_cents,
        user_id=user.id if user else None,
    )
    return CouponValidateOut(
        code=result.code,
        valid=result.valid,
        discount_type=result.coupon.discount_type if result.coupon else None,
        discount_value=result.coupon.discount_value if result.coupon else None,
        discount_cents=result.total_discount_cents,
        min_order_cents=result.coupon.min_order_cents if result.coupon else 0,
        message=result.message,
    )
