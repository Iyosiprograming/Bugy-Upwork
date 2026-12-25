from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, MoneyCents, TimestampMixin, new_uuid, utcnow

if TYPE_CHECKING:
    from app.models.payment import Payment
    from app.models.user import User


ORDER_STATUSES = (
    "pending_payment",
    "payment_processing",
    "paid",
    "processing",
    "shipped",
    "delivered",
    "cancelled",
    "refunded",
)

ALLOWED_ORDER_TRANSITIONS: dict[str, set[str]] = {
    "pending_payment": {"payment_processing", "paid", "cancelled"},
    "payment_processing": {"paid", "pending_payment", "cancelled"},
    "paid": {"processing", "cancelled", "refunded"},
    "processing": {"shipped", "cancelled", "refunded"},
    "shipped": {"delivered", "refunded"},
    "delivered": {"refunded"},
    "cancelled": {"refunded"},
    "refunded": set(),
}


class Order(Base, TimestampMixin):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending_payment', 'payment_processing', 'paid', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded')",
            name="ck_orders_status",
        ),
        CheckConstraint(
            "shipping_method IN ('standard', 'express')",
            name="ck_orders_shipping_method",
        ),
        CheckConstraint("subtotal_cents >= 0", name="ck_orders_subtotal_nonneg"),
        CheckConstraint("discount_cents >= 0", name="ck_orders_discount_nonneg"),
        CheckConstraint("shipping_cents >= 0", name="ck_orders_shipping_nonneg"),
        CheckConstraint("tax_cents >= 0", name="ck_orders_tax_nonneg"),
        CheckConstraint("total_cents >= 0", name="ck_orders_total_nonneg"),
        Index("ix_orders_order_number", "order_number", unique=True),
        Index("ix_orders_user_created", "user_id", "created_at"),
        Index("ix_orders_status", "status"),
        Index("ix_orders_idempotency_key", "idempotency_key"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_number: Mapped[str] = mapped_column(String(32), nullable=False)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="pending_payment")
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")

    # Money totals in exact integer cents
    subtotal_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False)
    discount_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    shipping_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    tax_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    total_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False)

    coupon_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("coupons.id", ondelete="SET NULL"), nullable=True
    )
    coupon_code: Mapped[str | None] = mapped_column(String(40), nullable=True)
    shipping_method: Mapped[str] = mapped_column(String(20), nullable=False, default="standard")

    # Immutable snapshot of shipping address at order time
    ship_recipient_name: Mapped[str] = mapped_column(String(120), nullable=False)
    ship_line1: Mapped[str] = mapped_column(String(200), nullable=False)
    ship_line2: Mapped[str | None] = mapped_column(String(200), nullable=True)
    ship_city: Mapped[str] = mapped_column(String(100), nullable=False)
    ship_state: Mapped[str] = mapped_column(String(100), nullable=False)
    ship_postal_code: Mapped[str] = mapped_column(String(30), nullable=False)
    ship_country: Mapped[str] = mapped_column(String(2), nullable=False, default="US")
    ship_phone: Mapped[str | None] = mapped_column(String(40), nullable=True)

    tracking_carrier: Mapped[str | None] = mapped_column(String(60), nullable=True)
    tracking_number: Mapped[str | None] = mapped_column(String(80), nullable=True)
    customer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)

    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    shipped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    refunded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    status_history: Mapped[list["OrderStatusHistory"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderStatusHistory.created_at",
    )
    payments: Mapped[list["Payment"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="Payment.created_at",
    )
    return_requests: Mapped[list["ReturnRequest"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="ReturnRequest.created_at",
    )


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
        CheckConstraint("unit_price_cents >= 0", name="ck_order_items_price_nonneg"),
        CheckConstraint("line_total_cents >= 0", name="ck_order_items_line_total_nonneg"),
        Index("ix_order_items_order_id", "order_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    variant_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("product_variants.id", ondelete="SET NULL"), nullable=True
    )
    product_name: Mapped[str] = mapped_column(String(180), nullable=False)
    variant_title: Mapped[str] = mapped_column(String(120), nullable=False)
    sku: Mapped[str] = mapped_column(String(64), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False)
    line_total_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"
    __table_args__ = (Index("ix_order_status_history_order_id", "order_id"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False
    )
    from_status: Mapped[str | None] = mapped_column(String(24), nullable=True)
    to_status: Mapped[str] = mapped_column(String(24), nullable=False)
    actor_user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    order: Mapped["Order"] = relationship(back_populates="status_history")


class ReturnRequest(Base, TimestampMixin):
    __tablename__ = "return_requests"
    __table_args__ = (
        CheckConstraint(
            "request_type IN ('cancellation', 'return')",
            name="ck_return_requests_type",
        ),
        CheckConstraint(
            "status IN ('requested', 'approved', 'rejected', 'completed')",
            name="ck_return_requests_status",
        ),
        CheckConstraint("refund_amount_cents >= 0", name="ck_return_requests_amount_nonneg"),
        Index("ix_return_requests_order_id", "order_id"),
        Index("ix_return_requests_status", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    order_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    request_type: Mapped[str] = mapped_column(String(20), nullable=False, default="return")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="requested")
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    refund_amount_cents: Mapped[int] = mapped_column(MoneyCents, nullable=False, default=0)
    restock_items: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    admin_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_by_user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    order: Mapped["Order"] = relationship(back_populates="return_requests")
