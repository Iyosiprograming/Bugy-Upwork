import math

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database import get_db
from app.errors import ConflictError
from app.models.coupon import Coupon
from app.models.order import ReturnRequest
from app.models.user import User
from app.repositories import order_repo
from app.schemas.admin import (
    AdminCustomerOut,
    AdminOrderStatusUpdate,
    AdminReturnResolveRequest,
    DashboardStatsOut,
    InventoryAdjustmentRequest,
    InventoryMovementOut,
    InventoryVariantItemOut,
)
from app.schemas.catalog import (
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
    ProductCardOut,
    ProductCreate,
    ProductDetailOut,
    ProductUpdate,
    ProductVariantCreate,
    ProductVariantOut,
    ProductVariantUpdate,
)
from app.schemas.common import PaginatedResponse
from app.schemas.coupon import CouponCreate, CouponOut, CouponUpdate
from app.schemas.order import OrderDetailOut, OrderSummaryOut, ReturnRequestOut
from app.services import (
    admin_service,
    catalog_service,
    coupon_service,
    inventory_service,
    order_service,
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)


@router.get("/stats", response_model=DashboardStatsOut)
def dashboard_stats(db: Session = Depends(get_db)):
    return admin_service.get_dashboard_stats(db)


# --- Categories ---
@router.get("/categories", response_model=list[CategoryOut])
def admin_list_categories(db: Session = Depends(get_db)):
    return catalog_service.get_categories(db, include_inactive=True)


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def admin_create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    return catalog_service.create_category(db, payload)


@router.patch("/categories/{category_id}", response_model=CategoryOut)
def admin_update_category(
    category_id: str, payload: CategoryUpdate, db: Session = Depends(get_db)
):
    return catalog_service.update_category(db, category_id, payload)


# --- Products & Variants ---
@router.get("/products", response_model=PaginatedResponse[ProductCardOut])
def admin_list_products(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return catalog_service.get_products_page(
        db,
        search=search,
        category_slug=category,
        page=page,
        page_size=page_size,
        include_inactive=True,
    )


@router.post("/products", response_model=ProductDetailOut, status_code=status.HTTP_201_CREATED)
def admin_create_product(
    payload: ProductCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return catalog_service.create_product(db, payload, actor_user_id=admin.id)


@router.patch("/products/{product_id}", response_model=ProductDetailOut)
def admin_update_product(
    product_id: str, payload: ProductUpdate, db: Session = Depends(get_db)
):
    return catalog_service.update_product(db, product_id, payload)


@router.post(
    "/products/{product_id}/variants",
    response_model=ProductVariantOut,
    status_code=status.HTTP_201_CREATED,
)
def admin_add_variant(
    product_id: str,
    payload: ProductVariantCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return catalog_service.add_variant(db, product_id, payload, actor_user_id=admin.id)


@router.patch("/variants/{variant_id}", response_model=ProductVariantOut)
def admin_update_variant(
    variant_id: str, payload: ProductVariantUpdate, db: Session = Depends(get_db)
):
    return catalog_service.update_variant(db, variant_id, payload)


# --- Inventory ---
@router.get("/inventory", response_model=list[InventoryVariantItemOut])
def admin_list_inventory(
    low_stock_only: bool = Query(default=False),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return admin_service.list_inventory_variants(
        db, low_stock_only=low_stock_only, search=search
    )


@router.post("/inventory/{variant_id}/adjust", response_model=ProductVariantOut)
def admin_adjust_inventory(
    variant_id: str,
    payload: InventoryAdjustmentRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    variant = inventory_service.adjust_inventory(
        db,
        variant_id=variant_id,
        delta=payload.delta,
        reason=payload.reason,
        actor_user_id=admin.id,
        note=payload.note,
    )
    return ProductVariantOut.model_validate(variant)


@router.get("/inventory/movements", response_model=list[InventoryMovementOut])
def admin_list_movements(
    variant_id: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return admin_service.list_inventory_movements(db, variant_id=variant_id, limit=limit)


# --- Orders ---
@router.get("/orders", response_model=PaginatedResponse[OrderSummaryOut])
def admin_list_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    orders, total = order_repo.list_orders(
        db, status=status_filter, search=search, page=page, page_size=page_size
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    return PaginatedResponse(
        items=[order_service.serialize_order_summary(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/orders/{order_id}", response_model=OrderDetailOut)
def admin_get_order(order_id: str, db: Session = Depends(get_db)):
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        from app.errors import NotFoundError

        raise NotFoundError("Order not found")
    return order_service.serialize_order_detail(order)


@router.patch("/orders/{order_id}/status", response_model=OrderDetailOut)
def admin_update_order_status(
    order_id: str,
    payload: AdminOrderStatusUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return order_service.admin_update_order_status(
        db, order_id=order_id, admin=admin, payload=payload
    )


# --- Coupons ---
@router.get("/coupons", response_model=list[CouponOut])
def admin_list_coupons(db: Session = Depends(get_db)):
    rows = db.execute(select(Coupon).order_by(Coupon.created_at.desc())).scalars().all()
    return [CouponOut.model_validate(c) for c in rows]


@router.post("/coupons", response_model=CouponOut, status_code=status.HTTP_201_CREATED)
def admin_create_coupon(payload: CouponCreate, db: Session = Depends(get_db)):
    code = payload.code.strip().upper()
    existing = db.execute(select(Coupon).where(Coupon.code == code)).scalars().first()
    if existing:
        raise ConflictError(f"Coupon code '{code}' already exists.")
    coupon = Coupon(
        code=code,
        description=payload.description,
        discount_type=payload.discount_type,
        discount_value=payload.discount_value,
        min_order_cents=payload.min_order_cents,
        max_discount_cents=payload.max_discount_cents,
        max_uses=payload.max_uses,
        max_uses_per_user=payload.max_uses_per_user,
        starts_at=payload.starts_at,
        expires_at=payload.expires_at,
        is_active=payload.is_active,
    )
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return CouponOut.model_validate(coupon)


@router.patch("/coupons/{coupon_id}", response_model=CouponOut)
def admin_update_coupon(
    coupon_id: str, payload: CouponUpdate, db: Session = Depends(get_db)
):
    coupon = coupon_service.require_coupon_by_id(db, coupon_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(coupon, field, value)
    db.commit()
    db.refresh(coupon)
    return CouponOut.model_validate(coupon)


# --- Customers ---
@router.get("/customers", response_model=list[AdminCustomerOut])
def admin_list_customers(db: Session = Depends(get_db)):
    return admin_service.list_customers(db)


# --- Returns & Cancellations ---
@router.get("/returns", response_model=list[ReturnRequestOut])
def admin_list_returns(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    stmt = select(ReturnRequest).order_by(ReturnRequest.created_at.desc())
    if status_filter:
        stmt = stmt.where(ReturnRequest.status == status_filter)
    return [ReturnRequestOut.model_validate(r) for r in db.execute(stmt).scalars().all()]


@router.patch("/returns/{return_id}", response_model=ReturnRequestOut)
def admin_resolve_return(
    return_id: str,
    payload: AdminReturnResolveRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return order_service.admin_resolve_return_request(
        db, return_id=return_id, admin=admin, payload=payload
    )
