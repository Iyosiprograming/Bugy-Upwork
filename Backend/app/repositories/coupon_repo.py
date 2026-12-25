from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.coupon import Coupon, CouponRedemption


def get_coupon_by_code(db: Session, code: str, for_update: bool = False) -> Coupon | None:
    normalized = code.strip().upper()
    stmt = select(Coupon).where(Coupon.code == normalized)
    if for_update and db.bind and db.bind.dialect.name == "postgresql":
        stmt = stmt.with_for_update()
    return db.execute(stmt).scalars().first()


def count_user_redemptions(db: Session, coupon_id: str, user_id: str) -> int:
    stmt = select(func.count(CouponRedemption.id)).where(
        CouponRedemption.coupon_id == coupon_id,
        CouponRedemption.user_id == user_id,
    )
    return int(db.execute(stmt).scalar_one())
