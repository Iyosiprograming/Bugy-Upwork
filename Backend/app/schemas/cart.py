from pydantic import BaseModel, Field


class CartItemAddRequest(BaseModel):
    variant_id: str
    quantity: int = Field(default=1, ge=1, le=50)


class CartItemUpdateRequest(BaseModel):
    quantity: int = Field(ge=1, le=50)


class CartCouponApplyRequest(BaseModel):
    code: str = Field(min_length=1, max_length=40)


class CartItemOut(BaseModel):
    id: str
    variant_id: str
    product_id: str
    product_name: str
    product_slug: str
    variant_title: str
    sku: str
    color: str | None = None
    size: str | None = None
    image_url: str | None = None
    quantity: int
    unit_price_cents: int
    previous_unit_price_cents: int
    price_changed: bool
    line_total_cents: int
    stock_quantity: int
    is_available: bool
    availability_issue: str | None = None


class CartOut(BaseModel):
    id: str
    guest_token: str | None = None
    item_count: int
    currency: str = "USD"
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    tax_cents: int
    total_cents: int
    free_shipping_threshold_cents: int
    amount_to_free_shipping_cents: int
    applied_coupon_code: str | None = None
    coupon_discount_type: str | None = None
    coupon_message: str | None = None
    coupon_valid: bool = False
    coupon_min_order_cents: int | None = None
    has_availability_issues: bool = False
    has_price_changes: bool = False
    items: list[CartItemOut] = []
