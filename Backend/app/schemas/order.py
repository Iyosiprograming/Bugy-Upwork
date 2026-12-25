from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel
from app.schemas.payment import PaymentOut


class ShippingAddressInput(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=120)
    line1: str = Field(min_length=3, max_length=200)
    line2: str | None = Field(default=None, max_length=200)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=2, max_length=30)
    country: str = Field(default="US", min_length=2, max_length=2)
    phone: str | None = Field(default=None, max_length=40)


class CheckoutQuoteRequest(BaseModel):
    shipping_method: Literal["standard", "express"] = "standard"
    coupon_code: str | None = None


class CheckoutQuoteOut(BaseModel):
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    currency: str = "USD"
    coupon_code: str | None = None
    coupon_message: str | None = None
    shipping_method: str


class CheckoutCreateRequest(BaseModel):
    address_id: str | None = None
    shipping_address: ShippingAddressInput | None = None
    shipping_method: Literal["standard", "express"] = "standard"
    coupon_code: str | None = None
    customer_note: str | None = Field(default=None, max_length=500)
    # Optional simulated card info for test checkout
    payment_outcome: Literal["succeed", "fail", "pending"] = "succeed"
    card_last4: str = Field(default="4242", pattern=r"^\d{4}$")
    process_payment_immediately: bool = True


class OrderItemOut(ORMModel):
    id: str
    product_id: str | None = None
    variant_id: str | None = None
    product_name: str
    variant_title: str
    sku: str
    image_url: str | None = None
    quantity: int
    unit_price_cents: int
    line_total_cents: int


class OrderStatusHistoryOut(ORMModel):
    id: str
    from_status: str | None = None
    to_status: str
    actor_user_id: str | None = None
    note: str | None = None
    created_at: datetime


class ReturnRequestOut(ORMModel):
    id: str
    order_id: str
    user_id: str
    request_type: str
    status: str
    reason: str
    refund_amount_cents: int
    restock_items: bool
    admin_note: str | None = None
    resolved_at: datetime | None = None
    created_at: datetime


class ReturnRequestCreate(BaseModel):
    request_type: Literal["cancellation", "return"] = "return"
    reason: str = Field(min_length=5, max_length=1000)


class CancelOrderRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class OrderSummaryOut(ORMModel):
    id: str
    order_number: str
    user_id: str
    status: str
    currency: str
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    item_count: int = 0
    coupon_code: str | None = None
    shipping_method: str
    payment_status: str | None = None
    is_simulated_payment: bool = True
    created_at: datetime
    paid_at: datetime | None = None
    shipped_at: datetime | None = None
    delivered_at: datetime | None = None


class OrderDetailOut(ORMModel):
    id: str
    order_number: str
    user_id: str
    customer_email: str | None = None
    customer_name: str | None = None
    status: str
    currency: str
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    coupon_code: str | None = None
    shipping_method: str
    ship_recipient_name: str
    ship_line1: str
    ship_line2: str | None = None
    ship_city: str
    ship_state: str
    ship_postal_code: str
    ship_country: str
    ship_phone: str | None = None
    tracking_carrier: str | None = None
    tracking_number: str | None = None
    customer_note: str | None = None
    created_at: datetime
    updated_at: datetime
    paid_at: datetime | None = None
    shipped_at: datetime | None = None
    delivered_at: datetime | None = None
    cancelled_at: datetime | None = None
    refunded_at: datetime | None = None
    items: list[OrderItemOut] = []
    status_history: list[OrderStatusHistoryOut] = []
    payments: list[PaymentOut] = []
    return_requests: list[ReturnRequestOut] = []


class CheckoutResponse(BaseModel):
    order: OrderDetailOut
    payment: PaymentOut | None = None
    payment_status: str | None = None
    message: str
