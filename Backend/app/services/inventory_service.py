from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.errors import InsufficientStockError, NotFoundError, ValidationDomainError
from app.models.catalog import ProductVariant
from app.models.inventory import InventoryMovement


def decrement_stock_for_order(
    db: Session,
    *,
    variant_id: str,
    quantity: int,
    order_id: str,
    actor_user_id: str | None = None,
    observed_stock: int | None = None,
) -> ProductVariant:
    if quantity <= 0:
        raise ValidationDomainError("Quantity must be positive")

    variant = db.execute(
        select(ProductVariant).where(ProductVariant.id == variant_id)
    ).scalars().first()
    if not variant or not variant.is_active:
        raise NotFoundError("Product variant not found or unavailable", code="variant_unavailable")

    before = observed_stock if observed_stock is not None else variant.stock_quantity
    if before < quantity:
        raise InsufficientStockError(
            sku=variant.sku, available=before, requested=quantity
        )

    after = before - quantity
    db.execute(
        update(ProductVariant)
        .where(ProductVariant.id == variant_id)
        .values(stock_quantity=after)
    )
    db.flush()
    db.refresh(variant)

    db.add(
        InventoryMovement(
            variant_id=variant.id,
            delta=-quantity,
            quantity_before=before,
            quantity_after=after,
            reason="sale",
            reference_type="order",
            reference_id=order_id,
            actor_user_id=actor_user_id,
            note=f"Stock decremented for order {order_id}",
        )
    )
    return variant


def has_order_been_restocked(db: Session, order_id: str) -> bool:
    existing = (
        db.execute(
            select(InventoryMovement.id).where(
                InventoryMovement.reference_type == "order",
                InventoryMovement.reference_id == order_id,
                InventoryMovement.reason.in_(("cancel_restock", "return_restock")),
            )
        )
        .scalars()
        .first()
    )
    return existing is not None


def restock_variant(
    db: Session,
    *,
    variant_id: str,
    quantity: int,
    reason: str,
    reference_type: str | None = None,
    reference_id: str | None = None,
    actor_user_id: str | None = None,
    note: str | None = None,
) -> ProductVariant:
    if quantity <= 0:
        raise ValidationDomainError("Restock quantity must be positive")

    stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
    if db.bind and db.bind.dialect.name == "postgresql":
        stmt = stmt.with_for_update()
    variant = db.execute(stmt).scalars().first()
    if not variant:
        raise NotFoundError("Product variant not found")

    before = variant.stock_quantity
    after = before + quantity
    variant.stock_quantity = after
    db.flush()

    db.add(
        InventoryMovement(
            variant_id=variant.id,
            delta=quantity,
            quantity_before=before,
            quantity_after=after,
            reason=reason,
            reference_type=reference_type,
            reference_id=reference_id,
            actor_user_id=actor_user_id,
            note=note,
        )
    )
    return variant


def adjust_inventory(
    db: Session,
    *,
    variant_id: str,
    delta: int,
    reason: str,
    actor_user_id: str | None = None,
    note: str | None = None,
) -> ProductVariant:
    if delta == 0:
        raise ValidationDomainError("Adjustment delta must be non-zero")

    stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
    if db.bind and db.bind.dialect.name == "postgresql":
        stmt = stmt.with_for_update()
    variant = db.execute(stmt).scalars().first()
    if not variant:
        raise NotFoundError("Product variant not found")

    before = variant.stock_quantity
    after = before + delta
    if after < 0:
        raise ValidationDomainError(
            f"Inventory adjustment would result in negative stock ({after}) for SKU {variant.sku}",
            code="negative_stock",
        )

    variant.stock_quantity = after
    db.add(
        InventoryMovement(
            variant_id=variant.id,
            delta=delta,
            quantity_before=before,
            quantity_after=after,
            reason=reason,
            reference_type="manual",
            reference_id=None,
            actor_user_id=actor_user_id,
            note=note,
        )
    )
    db.commit()
    db.refresh(variant)
    return variant
