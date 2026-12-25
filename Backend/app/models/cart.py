from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, MoneyCents, TimestampMixin, new_uuid
from app.models.catalog import ProductVariant

if TYPE_CHECKING:
    from app.models.user import User


class Cart(Base, TimestampMixin):
    __tablename__ = "carts"
    __table_args__ = (
        CheckConstraint(
            "(user_id IS NOT NULL AND guest_token IS NULL) OR (user_id IS NULL AND guest_token IS NOT NULL)",
            name="ck_carts_owner_exclusive",
        ),
        Index("ix_carts_user_id", "user_id", unique=True),
        Index("ix_carts_guest_token", "guest_token", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True
    )
    guest_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    applied_coupon_code: Mapped[str | None] = mapped_column(String(40), nullable=True)

    user: Mapped["User | None"] = relationship(back_populates="cart")
    items: Mapped[list["CartItem"]] = relationship(
        back_populates="cart",
        cascade="all, delete-orphan",
        order_by="CartItem.created_at",
    )


class CartItem(Base, TimestampMixin):
    __tablename__ = "cart_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_cart_items_quantity_positive"),
        CheckConstraint("unit_price_cents_snapshot >= 0", name="ck_cart_items_price_nonneg"),
        UniqueConstraint("cart_id", "variant_id", name="uq_cart_items_cart_variant"),
        Index("ix_cart_items_cart_id", "cart_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    cart_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("carts.id", ondelete="CASCADE"), nullable=False
    )
    variant_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price_cents_snapshot: Mapped[int] = mapped_column(MoneyCents, nullable=False)

    cart: Mapped["Cart"] = relationship(back_populates="items")
    variant: Mapped["ProductVariant"] = relationship()
