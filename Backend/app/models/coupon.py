from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, MoneyCents, TimestampMixin, new_uuid, utcnow


class Coupon(Base, TimestampMixin):
    __tablename__ = "coupons"
    __table_args__ = (
        CheckConstraint(
            "discount_type IN ('percentage', 'fixed_amount', 'free_shipping')",
            name="ck_coupons_discount_type",
        ),
        CheckConstraint("discount_value >= 0", name="ck_coupons_value_nonneg"),
        CheckConstraint("min_order_cents >= 0", name="ck_coupons_min_order_nonneg"),
        CheckConstraint("times_used >= 0", name="ck_coupons_times_used_nonneg"),
        Index("ix_coupons_code", "code", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    discount_type: Mapped[str] = mapped_column(String(24), nullable=False)
    # percentage: basis points (e.g. 2000 = 20%) or integer percent? Let's use integer percent (1..100) for clarity!
    # fixed_amount: integer cents
    # free_shipping: 0
    discount_value: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    min_order_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    max_discount_cents: Mapped[int | None] = mapped_column(MoneyCents, nullable=True)
    max_uses: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_uses_per_user: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    times_used: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class CouponRedemption(Base):
    __tablename__ = "coupon_redemptions"
    __table_args__ = (
        CheckConstraint("discount_applied_cents >= 0", name="ck_coupon_redemptions_discount_nonneg"),
        Index("ix_coupon_redemptions_coupon_user", "coupon_id", "user_id"),
        Index("ix_coupon_redemptions_order", "order_id", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    coupon_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("coupons.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    order_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False
    )
    discount_applied_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
