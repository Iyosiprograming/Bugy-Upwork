from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class CouponValidateRequest(BaseModel):
    code: str = Field(min_length=1, max_length=40)
    subtotal_cents: int = Field(ge=0)
    shipping_cents: int = Field(default=0, ge=0)


class CouponValidateOut(BaseModel):
    code: str
    valid: bool
    discount_type: str | None = None
    discount_value: int | None = None
    discount_cents: int = 0
    min_order_cents: int = 0
    message: str


class CouponOut(ORMModel):
    id: str
    code: str
    description: str
    discount_type: str
    discount_value: int
    min_order_cents: int
    max_discount_cents: int | None = None
    max_uses: int | None = None
    max_uses_per_user: int
    times_used: int
    starts_at: datetime | None = None
    expires_at: datetime | None = None
    is_active: bool
    created_at: datetime


class CouponCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    description: str = Field(default="", max_length=240)
    discount_type: Literal["percentage", "fixed_amount", "free_shipping"]
    discount_value: int = Field(default=0, ge=0)
    min_order_cents: int = Field(default=0, ge=0)
    max_discount_cents: int | None = Field(default=None, ge=0)
    max_uses: int | None = Field(default=None, ge=1)
    max_uses_per_user: int = Field(default=1, ge=1)
    starts_at: datetime | None = None
    expires_at: datetime | None = None
    is_active: bool = True


class CouponUpdate(BaseModel):
    description: str | None = Field(default=None, max_length=240)
    discount_value: int | None = Field(default=None, ge=0)
    min_order_cents: int | None = Field(default=None, ge=0)
    max_discount_cents: int | None = Field(default=None, ge=0)
    max_uses: int | None = Field(default=None, ge=1)
    max_uses_per_user: int | None = Field(default=None, ge=1)
    starts_at: datetime | None = None
    expires_at: datetime | None = None
    is_active: bool | None = None
