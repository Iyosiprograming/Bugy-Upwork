from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class PaymentOut(ORMModel):
    id: str
    order_id: str
    provider: str
    provider_reference: str
    is_simulated: bool
    status: str
    amount_cents: int
    currency: str
    card_last4: str | None = None
    card_brand: str | None = None
    failure_code: str | None = None
    failure_message: str | None = None
    created_at: datetime
    updated_at: datetime


class ProcessPaymentRequest(BaseModel):
    order_id: str
    outcome: Literal["succeed", "fail", "pending"] = "succeed"
    card_last4: str = Field(default="4242", pattern=r"^\d{4}$")


class SimulatedWebhookRequest(BaseModel):
    event_id: str = Field(min_length=4, max_length=120)
    event_type: Literal["payment.succeeded", "payment.failed", "payment.refunded"]
    provider_reference: str
    failure_code: str | None = None
    failure_message: str | None = None


class PaymentEventOut(ORMModel):
    id: str
    payment_id: str | None = None
    provider: str
    provider_event_id: str
    event_type: str
    processed: bool
    processed_at: datetime | None = None
    created_at: datetime
