import hashlib
import hmac
import json

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.config import get_settings
from app.database import get_db
from app.models.user import User
from app.schemas.payment import (
    PaymentEventOut,
    PaymentOut,
    ProcessPaymentRequest,
    SimulatedWebhookRequest,
)
from app.services import payment_service

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/process", response_model=PaymentOut)
def retry_payment(
    payload: ProcessPaymentRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payment = payment_service.process_retry_payment(
        db,
        order_id=payload.order_id,
        user=user,
        outcome=payload.outcome,
        card_last4=payload.card_last4,
        idempotency_key=idempotency_key,
    )
    return PaymentOut.model_validate(payment)


@router.post("/webhooks/{provider_name}")
async def receive_webhook(
    provider_name: str,
    request: Request,
    x_webhook_signature: str | None = Header(default=None, alias="X-Webhook-Signature"),
    db: Session = Depends(get_db),
):
    raw_body = await request.body()
    payload = json.loads(raw_body.decode("utf-8"))
    event, duplicate = payment_service.handle_webhook_event(
        db,
        provider_name=provider_name,
        raw_body=raw_body,
        signature=x_webhook_signature,
        payload=payload,
        skip_signature_check=False,
    )
    return {
        "received": True,
        "duplicate": duplicate,
        "event": PaymentEventOut.model_validate(event).model_dump(mode="json"),
    }


@router.post("/simulate-webhook")
def trigger_simulated_webhook(
    payload: SimulatedWebhookRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin-only helper to dispatch a signed local simulated payment webhook."""
    raw = json.dumps(payload.model_dump()).encode("utf-8")
    secret = get_settings().payment_webhook_secret.encode("utf-8")
    sig = hmac.new(secret, raw, hashlib.sha256).hexdigest()
    event, duplicate = payment_service.handle_webhook_event(
        db,
        provider_name="simulated",
        raw_body=raw,
        signature=sig,
        payload=payload.model_dump(),
        skip_signature_check=False,
    )
    return {
        "received": True,
        "duplicate": duplicate,
        "event": PaymentEventOut.model_validate(event).model_dump(mode="json"),
    }
