import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError
from app.models.order import Order, OrderStatusHistory
from app.models.payment import Payment, PaymentEvent
from app.models.user import User
from app.repositories import order_repo
from app.services import inventory_service
from app.services.payment_providers import get_payment_provider


def create_and_process_payment(
    db: Session,
    *,
    order: Order,
    outcome: str = "succeed",
    card_last4: str = "4242",
    idempotency_key: str | None = None,
) -> Payment:
    provider = get_payment_provider()
    result = provider.charge(
        order_number=order.order_number,
        amount_cents=order.total_cents,
        currency=order.currency,
        outcome=outcome,
        card_last4=card_last4,
        idempotency_key=idempotency_key,
    )

    payment = Payment(
        order_id=order.id,
        provider=result.provider,
        provider_reference=result.provider_reference,
        is_simulated=result.is_simulated,
        status=result.status,
        amount_cents=order.total_cents,
        currency=order.currency,
        card_last4=result.card_last4,
        card_brand=result.card_brand,
        failure_code=result.failure_code,
        failure_message=result.failure_message,
        idempotency_key=idempotency_key,
    )
    db.add(payment)
    db.flush()

    now = datetime.now(timezone.utc)
    previous_status = order.status
    if result.status == "succeeded":
        order.status = "paid"
        order.paid_at = now
        db.add(
            OrderStatusHistory(
                order_id=order.id,
                from_status=previous_status,
                to_status="paid",
                actor_user_id=order.user_id,
                note=f"Payment succeeded ({result.provider_reference})",
            )
        )
        if order.coupon_id:
            from app.models.coupon import Coupon, CouponRedemption
            from app.services import coupon_service

            already = db.execute(
                select(CouponRedemption.id).where(CouponRedemption.order_id == order.id)
            ).scalars().first()
            if not already:
                coupon_obj = db.get(Coupon, order.coupon_id)
                if coupon_obj:
                    coupon_service.record_redemption(
                        db,
                        coupon=coupon_obj,
                        user_id=order.user_id,
                        order_id=order.id,
                        discount_applied_cents=order.discount_cents,
                    )
    elif result.status == "pending":
        order.status = "payment_processing"
        db.add(
            OrderStatusHistory(
                order_id=order.id,
                from_status=previous_status,
                to_status="payment_processing",
                actor_user_id=order.user_id,
                note=f"Payment pending confirmation ({result.provider_reference})",
            )
        )
    elif result.status == "failed":
        order.status = "payment_processing"
        db.add(
            OrderStatusHistory(
                order_id=order.id,
                from_status=previous_status,
                to_status="payment_processing",
                actor_user_id=order.user_id,
                note=f"Payment declined: {result.failure_message or 'declined'}",
            )
        )

    db.flush()
    return payment


def process_retry_payment(
    db: Session,
    *,
    order_id: str,
    user: User,
    outcome: str = "succeed",
    card_last4: str = "4242",
    idempotency_key: str | None = None,
) -> Payment:
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        raise NotFoundError("Order not found")
    if order.user_id != user.id and user.role != "admin":
        raise ForbiddenError("You do not have access to this order.")
    if order.status not in ("pending_payment", "payment_processing"):
        raise ConflictError(
            f"Order in status '{order.status}' cannot accept a new payment.",
            code="order_not_payable",
        )

    payment = create_and_process_payment(
        db,
        order=order,
        outcome=outcome,
        card_last4=card_last4,
        idempotency_key=idempotency_key,
    )
    db.commit()
    db.refresh(payment)
    return payment


def handle_webhook_event(
    db: Session,
    *,
    provider_name: str,
    raw_body: bytes,
    signature: str | None,
    payload: dict,
    skip_signature_check: bool = False,
) -> tuple[PaymentEvent, bool]:
    provider = get_payment_provider()
    if not skip_signature_check and not provider.verify_webhook_signature(raw_body, signature):
        raise UnauthorizedError("Invalid webhook signature.", code="invalid_webhook_signature")

    event_id = payload.get("event_id")
    event_type = payload.get("event_type")
    provider_reference = payload.get("provider_reference")
    if not event_id or not event_type or not provider_reference:
        raise ConflictError("Malformed webhook payload.", code="invalid_webhook_payload")

    existing = (
        db.execute(
            select(PaymentEvent).where(
                PaymentEvent.provider == provider_name,
                PaymentEvent.provider_event_id == event_id,
            )
        )
        .scalars()
        .first()
    )
    if existing:
        return existing, True

    payment = (
        db.execute(select(Payment).where(Payment.provider_reference == provider_reference))
        .scalars()
        .first()
    )
    if not payment:
        raise NotFoundError("Referenced payment not found", code="payment_not_found")

    event = PaymentEvent(
        payment_id=payment.id,
        provider=provider_name,
        provider_event_id=event_id,
        event_type=event_type,
        payload_json=json.dumps(payload),
        processed=False,
    )
    db.add(event)
    db.flush()

    order = order_repo.get_order_by_id(db, payment.order_id)
    now = datetime.now(timezone.utc)
    if order:
        if event_type == "payment.succeeded" and payment.status != "succeeded":
            payment.status = "succeeded"
            if order.status in ("pending_payment", "payment_processing"):
                prev = order.status
                order.status = "paid"
                order.paid_at = now
                db.add(
                    OrderStatusHistory(
                        order_id=order.id,
                        from_status=prev,
                        to_status="paid",
                        note=f"Confirmed by webhook {event_id}",
                    )
                )
                if order.coupon_id:
                    from app.models.coupon import Coupon, CouponRedemption
                    from app.services import coupon_service

                    already = db.execute(
                        select(CouponRedemption.id).where(CouponRedemption.order_id == order.id)
                    ).scalars().first()
                    if not already:
                        coupon_obj = db.get(Coupon, order.coupon_id)
                        if coupon_obj:
                            coupon_service.record_redemption(
                                db,
                                coupon=coupon_obj,
                                user_id=order.user_id,
                                order_id=order.id,
                                discount_applied_cents=order.discount_cents,
                            )
        elif event_type == "payment.failed" and payment.status not in ("succeeded", "refunded"):
            payment.status = "failed"
            payment.failure_code = payload.get("failure_code") or "webhook_declined"
            payment.failure_message = payload.get("failure_message") or "Payment failed via webhook."
            if order.status == "payment_processing":
                order.status = "pending_payment"
                db.add(
                    OrderStatusHistory(
                        order_id=order.id,
                        from_status="payment_processing",
                        to_status="pending_payment",
                        note=f"Payment failed via webhook {event_id}",
                    )
                )
        elif event_type == "payment.refunded" and payment.status != "refunded":
            payment.status = "refunded"
            if order.status != "refunded":
                prev = order.status
                order.status = "refunded"
                order.refunded_at = now
                db.add(
                    OrderStatusHistory(
                        order_id=order.id,
                        from_status=prev,
                        to_status="refunded",
                        note=f"Refunded via webhook {event_id}",
                    )
                )
                if not inventory_service.has_order_been_restocked(db, order.id):
                    for item in order.items:
                        if item.variant_id:
                            inventory_service.restock_variant(
                                db,
                                variant_id=item.variant_id,
                                quantity=item.quantity,
                                reason="return_restock",
                                reference_type="order",
                                reference_id=order.id,
                                note=f"Restocked via refund webhook {event_id}",
                            )

    event.processed = True
    event.processed_at = now
    db.commit()
    db.refresh(event)
    return event, False
