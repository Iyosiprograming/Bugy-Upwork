from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.order import Order


def _order_detail_options():
    return (
        joinedload(Order.user),
        selectinload(Order.items),
        selectinload(Order.status_history),
        selectinload(Order.payments),
        selectinload(Order.return_requests),
    )


def get_order_by_id(db: Session, order_id: str) -> Order | None:
    stmt = (
        select(Order)
        .options(*_order_detail_options())
        .where(Order.id == order_id)
        .execution_options(populate_existing=True)
    )
    return db.execute(stmt).scalars().first()


def get_order_by_number(db: Session, order_number: str) -> Order | None:
    stmt = select(Order).options(*_order_detail_options()).where(Order.order_number == order_number)
    return db.execute(stmt).scalars().first()


def get_order_by_idempotency_key(db: Session, user_id: str, idempotency_key: str) -> Order | None:
    stmt = (
        select(Order)
        .options(*_order_detail_options())
        .where(Order.user_id == user_id, Order.idempotency_key == idempotency_key)
    )
    return db.execute(stmt).scalars().first()


def list_orders(
    db: Session,
    *,
    user_id: str | None = None,
    status: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Order], int]:
    stmt = select(Order).options(
        joinedload(Order.user),
        selectinload(Order.items),
        selectinload(Order.payments),
    )
    count_stmt = select(func.count(Order.id))

    conditions = []
    if user_id:
        conditions.append(Order.user_id == user_id)
    if status:
        conditions.append(Order.status == status)
    if search:
        term = f"%{search.strip()}%"
        conditions.append(Order.order_number.ilike(term))

    if conditions:
        stmt = stmt.where(*conditions)
        count_stmt = count_stmt.where(*conditions)

    total = int(db.execute(count_stmt).scalar_one())
    items = list(
        db.execute(
            stmt.order_by(Order.created_at.desc(), Order.id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .unique()
        .all()
    )
    return items, total
