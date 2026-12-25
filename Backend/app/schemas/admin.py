from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


class DashboardStatsOut(BaseModel):
    total_revenue_cents: int
    paid_orders_count: int
    total_orders_count: int
    pending_orders_count: int
    average_order_value_cents: int
    total_customers: int
    active_products_count: int
    low_stock_variants_count: int
    out_of_stock_variants_count: int
    open_return_requests_count: int
    revenue_by_status: dict[str, int]
    orders_by_status: dict[str, int]
    recent_orders: list[dict]


class InventoryAdjustmentRequest(BaseModel):
    delta: int
    reason: Literal["manual_adjustment", "restock_delivery", "damage_writeoff"] = "manual_adjustment"
    note: str | None = Field(default=None, max_length=400)

    @field_validator("delta")
    @classmethod
    def _nonzero_delta(cls, v: int) -> int:
        if v == 0:
            raise ValueError("delta must be non-zero")
        return v


class InventoryMovementOut(ORMModel):
    id: str
    variant_id: str
    sku: str | None = None
    product_name: str | None = None
    variant_title: str | None = None
    delta: int
    quantity_before: int
    quantity_after: int
    reason: str
    reference_type: str | None = None
    reference_id: str | None = None
    actor_user_id: str | None = None
    note: str | None = None
    created_at: datetime


class InventoryVariantItemOut(BaseModel):
    variant_id: str
    product_id: str
    product_name: str
    variant_title: str
    sku: str
    category_name: str
    price_cents: int
    stock_quantity: int
    low_stock_threshold: int
    is_low_stock: bool
    is_active: bool


class AdminOrderStatusUpdate(BaseModel):
    status: Literal[
        "pending_payment",
        "payment_processing",
        "paid",
        "processing",
        "shipped",
        "delivered",
        "cancelled",
        "refunded",
    ]
    note: str | None = Field(default=None, max_length=500)
    tracking_carrier: str | None = Field(default=None, max_length=60)
    tracking_number: str | None = Field(default=None, max_length=80)


class AdminReturnResolveRequest(BaseModel):
    status: Literal["approved", "rejected", "completed"]
    admin_note: str | None = Field(default=None, max_length=500)
    refund_amount_cents: int | None = Field(default=None, ge=0)
    restock_items: bool | None = None


class AdminCustomerOut(BaseModel):
    id: str
    email: str
    full_name: str
    phone: str | None = None
    role: str
    is_active: bool
    orders_count: int
    lifetime_spent_cents: int
    created_at: datetime
