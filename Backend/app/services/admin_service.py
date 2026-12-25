from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Product, ProductVariant
from app.models.inventory import InventoryMovement
from app.models.order import Order, ReturnRequest
from app.models.user import User
from app.schemas.admin import (
    AdminCustomerOut,
    DashboardStatsOut,
    InventoryMovementOut,
    InventoryVariantItemOut,
)


def get_dashboard_stats(db: Session) -> DashboardStatsOut:
    revenue_statuses = ("paid", "processing", "shipped", "delivered")
    total_revenue = int(
        db.execute(
            select(func.coalesce(func.sum(Order.total_cents), 0)).where(
                Order.status.in_(revenue_statuses)
            )
        ).scalar_one()
    )
    paid_count = int(
        db.execute(
            select(func.count(Order.id)).where(Order.status.in_(revenue_statuses))
        ).scalar_one()
    )
    total_orders = int(db.execute(select(func.count(Order.id))).scalar_one())
    pending_orders = int(
        db.execute(
            select(func.count(Order.id)).where(
                Order.status.in_(("pending_payment", "payment_processing"))
            )
        ).scalar_one()
    )
    aov = total_revenue // paid_count if paid_count > 0 else 0

    total_customers = int(
        db.execute(select(func.count(User.id)).where(User.role == "customer")).scalar_one()
    )
    active_products = int(
        db.execute(select(func.count(Product.id)).where(Product.is_active.is_(True))).scalar_one()
    )
    low_stock = int(
        db.execute(
            select(func.count(ProductVariant.id)).where(
                ProductVariant.is_active.is_(True),
                ProductVariant.stock_quantity > 0,
                ProductVariant.stock_quantity <= ProductVariant.low_stock_threshold,
            )
        ).scalar_one()
    )
    out_of_stock = int(
        db.execute(
            select(func.count(ProductVariant.id)).where(
                ProductVariant.is_active.is_(True),
                ProductVariant.stock_quantity == 0,
            )
        ).scalar_one()
    )
    open_returns = int(
        db.execute(
            select(func.count(ReturnRequest.id)).where(ReturnRequest.status == "requested")
        ).scalar_one()
    )

    by_status_rows = db.execute(
        select(Order.status, func.count(Order.id), func.coalesce(func.sum(Order.total_cents), 0))
        .group_by(Order.status)
    ).all()
    orders_by_status = {row[0]: int(row[1]) for row in by_status_rows}
    revenue_by_status = {row[0]: int(row[2]) for row in by_status_rows}

    recent = (
        db.execute(
            select(Order).options(joinedload(Order.user)).order_by(Order.created_at.desc()).limit(8)
        )
        .scalars()
        .all()
    )
    recent_orders = [
        {
            "id": o.id,
            "order_number": o.order_number,
            "customer_name": o.user.full_name if o.user else o.ship_recipient_name,
            "status": o.status,
            "total_cents": o.total_cents,
            "created_at": o.created_at.isoformat(),
        }
        for o in recent
    ]

    return DashboardStatsOut(
        total_revenue_cents=total_revenue,
        paid_orders_count=paid_count,
        total_orders_count=total_orders,
        pending_orders_count=pending_orders,
        average_order_value_cents=aov,
        total_customers=total_customers,
        active_products_count=active_products,
        low_stock_variants_count=low_stock,
        out_of_stock_variants_count=out_of_stock,
        open_return_requests_count=open_returns,
        revenue_by_status=revenue_by_status,
        orders_by_status=orders_by_status,
        recent_orders=recent_orders,
    )


def list_inventory_variants(
    db: Session, *, low_stock_only: bool = False, search: str | None = None
) -> list[InventoryVariantItemOut]:
    stmt = (
        select(ProductVariant)
        .options(joinedload(ProductVariant.product).joinedload(Product.category))
        .order_by(ProductVariant.stock_quantity.asc(), ProductVariant.sku.asc())
    )
    if low_stock_only:
        stmt = stmt.where(ProductVariant.stock_quantity <= ProductVariant.low_stock_threshold)
    variants = list(db.execute(stmt).scalars().all())
    result = []
    term = search.strip().lower() if search else None
    for v in variants:
        if term and term not in v.sku.lower() and term not in v.product.name.lower() and term not in v.title.lower():
            continue
        result.append(
            InventoryVariantItemOut(
                variant_id=v.id,
                product_id=v.product_id,
                product_name=v.product.name,
                variant_title=v.title,
                sku=v.sku,
                category_name=v.product.category.name if v.product.category else "",
                price_cents=v.price_cents,
                stock_quantity=v.stock_quantity,
                low_stock_threshold=v.low_stock_threshold,
                is_low_stock=v.stock_quantity <= v.low_stock_threshold,
                is_active=v.is_active,
            )
        )
    return result


def list_inventory_movements(db: Session, *, variant_id: str | None = None, limit: int = 100) -> list[InventoryMovementOut]:
    stmt = (
        select(InventoryMovement)
        .options(joinedload(InventoryMovement.variant).joinedload(ProductVariant.product))
        .order_by(InventoryMovement.created_at.desc())
        .limit(limit)
    )
    if variant_id:
        stmt = stmt.where(InventoryMovement.variant_id == variant_id)
    rows = db.execute(stmt).scalars().all()
    return [
        InventoryMovementOut(
            id=m.id,
            variant_id=m.variant_id,
            sku=m.variant.sku if m.variant else None,
            product_name=m.variant.product.name if (m.variant and m.variant.product) else None,
            variant_title=m.variant.title if m.variant else None,
            delta=m.delta,
            quantity_before=m.quantity_before,
            quantity_after=m.quantity_after,
            reason=m.reason,
            reference_type=m.reference_type,
            reference_id=m.reference_id,
            actor_user_id=m.actor_user_id,
            note=m.note,
            created_at=m.created_at,
        )
        for m in rows
    ]


def list_customers(db: Session) -> list[AdminCustomerOut]:
    users = (
        db.execute(select(User).order_by(User.created_at.desc())).scalars().all()
    )
    spend_rows = db.execute(
        select(
            Order.user_id,
            func.count(Order.id),
            func.coalesce(func.sum(Order.total_cents), 0),
        )
        .where(Order.status.in_(("paid", "processing", "shipped", "delivered")))
        .group_by(Order.user_id)
    ).all()
    all_counts = dict(
        db.execute(select(Order.user_id, func.count(Order.id)).group_by(Order.user_id)).all()
    )
    spend_map = {r[0]: int(r[2]) for r in spend_rows}
    return [
        AdminCustomerOut(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            phone=u.phone,
            role=u.role,
            is_active=u.is_active,
            orders_count=int(all_counts.get(u.id, 0)),
            lifetime_spent_cents=spend_map.get(u.id, 0),
            created_at=u.created_at,
        )
        for u in users
    ]
