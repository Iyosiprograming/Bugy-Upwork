from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError, ValidationDomainError
from app.models.coupon import Coupon, CouponRedemption
from app.repositories import coupon_repo
from app.services.pricing_service import calculate_percentage_cents


@dataclass
class CouponEvaluation:
    valid: bool
    coupon: Coupon | None
    code: str
    product_discount_cents: int
    free_shipping: bool
    total_discount_cents: int
    message: str


def _ensure_aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def evaluate_coupon(
    db: Session,
    *,
    code: str,
    subtotal_cents: int,
    shipping_cents: int = 0,
    user_id: str | None = None,
    for_update: bool = False,
) -> CouponEvaluation:
    normalized = code.strip().upper()
    coupon = coupon_repo.get_coupon_by_code(db, normalized, for_update=for_update)
    if not coupon:
        return CouponEvaluation(
            valid=False,
            coupon=None,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message="Coupon code not found.",
        )

    now = datetime.now(timezone.utc)
    if not coupon.is_active:
        return CouponEvaluation(
            valid=False,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message="This coupon is no longer active.",
        )

    starts_at = _ensure_aware(coupon.starts_at)
    expires_at = _ensure_aware(coupon.expires_at)
    if starts_at and starts_at > now:
        return CouponEvaluation(
            valid=False,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message="This coupon is not active yet.",
        )
    if expires_at and expires_at <= now:
        return CouponEvaluation(
            valid=False,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message="This coupon has expired.",
        )

    if coupon.max_uses is not None and coupon.times_used >= coupon.max_uses:
        return CouponEvaluation(
            valid=False,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message="This coupon has reached its maximum redemption limit.",
        )

    if user_id and coupon.max_uses_per_user > 0:
        used_by_user = coupon_repo.count_user_redemptions(db, coupon.id, user_id)
        if used_by_user >= coupon.max_uses_per_user:
            return CouponEvaluation(
                valid=False,
                coupon=coupon,
                code=normalized,
                product_discount_cents=0,
                free_shipping=False,
                total_discount_cents=0,
                message="You have already used this coupon the maximum number of times.",
            )

    if subtotal_cents < coupon.min_order_cents:
        min_dollars = coupon.min_order_cents / 100
        return CouponEvaluation(
            valid=False,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=False,
            total_discount_cents=0,
            message=f"Minimum order of ${min_dollars:,.2f} required for code {normalized}.",
        )

    if coupon.discount_type == "percentage":
        discount = calculate_percentage_cents(subtotal_cents, coupon.discount_value)
        if coupon.max_discount_cents is not None:
            discount = min(discount, coupon.max_discount_cents)
        discount = min(discount, subtotal_cents)
        return CouponEvaluation(
            valid=True,
            coupon=coupon,
            code=normalized,
            product_discount_cents=discount,
            free_shipping=False,
            total_discount_cents=discount,
            message=f"{coupon.discount_value}% discount applied.",
        )

    if coupon.discount_type == "fixed_amount":
        discount = min(coupon.discount_value, subtotal_cents)
        return CouponEvaluation(
            valid=True,
            coupon=coupon,
            code=normalized,
            product_discount_cents=discount,
            free_shipping=False,
            total_discount_cents=discount,
            message=f"${discount / 100:,.2f} discount applied.",
        )

    if coupon.discount_type == "free_shipping":
        return CouponEvaluation(
            valid=True,
            coupon=coupon,
            code=normalized,
            product_discount_cents=0,
            free_shipping=True,
            total_discount_cents=shipping_cents,
            message="Free standard shipping applied.",
        )

    raise ValidationDomainError("Unsupported coupon discount type")


def record_redemption(
    db: Session,
    *,
    coupon: Coupon,
    user_id: str | None,
    order_id: str,
    discount_applied_cents: int,
) -> CouponRedemption:
    coupon.times_used += 1
    redemption = CouponRedemption(
        coupon_id=coupon.id,
        user_id=user_id,
        order_id=order_id,
        discount_applied_cents=discount_applied_cents,
    )
    db.add(redemption)
    db.flush()
    return redemption


def require_coupon_by_id(db: Session, coupon_id: str) -> Coupon:
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise NotFoundError("Coupon not found")
    return coupon
