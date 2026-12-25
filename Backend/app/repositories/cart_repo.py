from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.cart import Cart, CartItem
from app.models.catalog import Product, ProductVariant


def _cart_options():
    return (
        selectinload(Cart.items)
        .joinedload(CartItem.variant)
        .joinedload(ProductVariant.product)
        .selectinload(Product.images),
    )


def get_cart_by_user_id(db: Session, user_id: str) -> Cart | None:
    stmt = (
        select(Cart)
        .options(*_cart_options())
        .where(Cart.user_id == user_id)
        .execution_options(populate_existing=True)
    )
    return db.execute(stmt).scalars().first()


def get_cart_by_guest_token(db: Session, guest_token: str) -> Cart | None:
    stmt = (
        select(Cart)
        .options(*_cart_options())
        .where(Cart.guest_token == guest_token)
        .execution_options(populate_existing=True)
    )
    return db.execute(stmt).scalars().first()


def get_cart_by_id(db: Session, cart_id: str) -> Cart | None:
    stmt = (
        select(Cart)
        .options(*_cart_options())
        .where(Cart.id == cart_id)
        .execution_options(populate_existing=True)
    )
    return db.execute(stmt).scalars().first()
