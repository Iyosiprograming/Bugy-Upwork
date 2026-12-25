import math
import secrets
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import (
    ConflictError,
    ForbiddenError,
    InvalidStateTransitionError,
    NotFoundError,
    ValidationDomainError,
)
from app.models.order import (
    ALLOWED_ORDER_TRANSITIONS,
    Order,
    OrderItem,
    OrderStatusHistory,
    ReturnRequest,
)
from app.models.user import Address, User
from app.repositories import cart_repo, order_repo
from app.schemas.admin import AdminOrderStatusUpdate, AdminReturnResolveRequest
from app.schemas.common import PaginatedResponse
from app.schemas.order import (
    CheckoutCreateRequest,
    CheckoutQuoteOut,
    CheckoutQuoteRequest,
    CheckoutResponse,
    OrderDetailOut,
    OrderItemOut,
    OrderStatusHistoryOut,
    OrderSummaryOut,
    ReturnRequestCreate,
    ReturnRequestOut,
)
from app.schemas.payment import PaymentOut
from app.services import coupon_service, inventory_service, payment_service
from app.services.pricing_service import calculate_order_totals, calculate_shipping_cents


def _generate_order_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = secrets.token_hex(3).upper()
    return f"KG-{stamp}-{suffix}"


def serialize_order_summary(order: Order) -> OrderSummaryOut:
    latest_payment = order.payments[-1] if order.payments else None
    return OrderSummaryOut(
        id=order.id,
        order_number=order.order_number,
        user_id=order.user_id,
        status=order.status,
        currency=order.currency,
        subtotal_cents=order.subtotal_cents,
        discount_cents=order.discount_cents,
        shipping_cents=order.shipping_cents,
        tax_cents=order.tax_cents,
        total_cents=order.total_cents,
        item_count=sum(i.quantity for i in order.items),
        coupon_code=order.coupon_code,
        shipping_method=order.shipping_method,
        payment_status=latest_payment.status if latest_payment else None,
        is_simulated_payment=latest_payment.is_simulated if latest_payment else True,
        created_at=order.created_at,
        paid_at=order.paid_at,
        shipped_at=order.shipped_at,
        delivered_at=order.delivered_at,
    )


def serialize_order_detail(order: Order) -> OrderDetailOut:
    return OrderDetailOut(
        id=order.id,
        order_number=order.order_number,
        user_id=order.user_id,
        customer_email=order.user.email if order.user else None,
        customer_name=order.user.full_name if order.user else None,
        status=order.status,
        currency=order.currency,
        subtotal_cents=order.subtotal_cents,
        discount_cents=order.discount_cents,
        shipping_cents=order.shipping_cents,
        tax_cents=order.tax_cents,
        total_cents=order.total_cents,
        coupon_code=order.coupon_code,
        shipping_method=order.shipping_method,
        ship_recipient_name=order.ship_recipient_name,
        ship_line1=order.ship_line1,
        ship_line2=order.ship_line2,
        ship_city=order.ship_city,
        ship_state=order.ship_state,
        ship_postal_code=order.ship_postal_code,
        ship_country=order.ship_country,
        ship_phone=order.ship_phone,
        tracking_carrier=order.tracking_carrier,
        tracking_number=order.tracking_number,
        customer_note=order.customer_note,
        created_at=order.created_at,
        updated_at=order.updated_at,
        paid_at=order.paid_at,
        shipped_at=order.shipped_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        refunded_at=order.refunded_at,
        items=[OrderItemOut.model_validate(i) for i in order.items],
        status_history=[OrderStatusHistoryOut.model_validate(h) for h in order.status_history],
        payments=[PaymentOut.model_validate(p) for p in order.payments],
        return_requests=[ReturnRequestOut.model_validate(r) for r in order.return_requests],
    )


def get_checkout_quote(
    db: Session, *, user: User, payload: CheckoutQuoteRequest
) -> CheckoutQuoteOut:
    cart = cart_repo.get_cart_by_user_id(db, user.id)
    if not cart or not cart.items:
        raise ValidationDomainError("Your cart is empty.", code="empty_cart")

    subtotal = sum(ci.variant.price_cents * ci.quantity for ci in cart.items if ci.variant)
    base_shipping = calculate_shipping_cents(subtotal, payload.shipping_method)

    coupon_code = payload.coupon_code or cart.applied_coupon_code
    product_discount = 0
    free_shipping = False
    coupon_message = None
    applied_code = None
    if coupon_code:
        evaluation = coupon_service.evaluate_coupon(
            db,
            code=coupon_code,
            subtotal_cents=subtotal,
            shipping_cents=base_shipping,
            user_id=user.id,
        )
        coupon_message = evaluation.message
        if evaluation.valid:
            product_discount = evaluation.product_discount_cents
            free_shipping = evaluation.free_shipping
            applied_code = evaluation.code

    totals = calculate_order_totals(
        subtotal_cents=subtotal,
        shipping_method=payload.shipping_method,
        product_discount_cents=product_discount,
        free_shipping=free_shipping,
    )
    return CheckoutQuoteOut(
        subtotal_cents=totals["subtotal_cents"],
        discount_cents=totals["discount_cents"],
        shipping_cents=totals["shipping_cents"],
        tax_cents=totals["tax_cents"],
        total_cents=totals["total_cents"],
        coupon_code=applied_code,
        coupon_message=coupon_message,
        shipping_method=payload.shipping_method,
    )


def create_order_from_cart(
    db: Session,
    *,
    user: User,
    payload: CheckoutCreateRequest,
    idempotency_key: str | None = None,
) -> CheckoutResponse:
    if idempotency_key:
        existing_order = order_repo.get_order_by_idempotency_key(db, user.id, idempotency_key)
        if existing_order:
            latest_payment = existing_order.payments[-1] if existing_order.payments else None
            return CheckoutResponse(
                order=serialize_order_detail(existing_order),
                payment=PaymentOut.model_validate(latest_payment) if latest_payment else None,
                payment_status=latest_payment.status if latest_payment else None,
                message="Order already created for this checkout request.",
            )

    # Resolve shipping address
    if payload.address_id:
        addr = (
            db.execute(
                select(Address).where(Address.id == payload.address_id, Address.user_id == user.id)
            )
            .scalars()
            .first()
        )
        if not addr:
            raise NotFoundError("Selected shipping address not found.")
        ship_fields = {
            "ship_recipient_name": addr.recipient_name,
            "ship_line1": addr.line1,
            "ship_line2": addr.line2,
            "ship_city": addr.city,
            "ship_state": addr.state,
            "ship_postal_code": addr.postal_code,
            "ship_country": addr.country.upper(),
            "ship_phone": addr.phone,
        }
    elif payload.shipping_address:
        sa = payload.shipping_address
        ship_fields = {
            "ship_recipient_name": sa.recipient_name.strip(),
            "ship_line1": sa.line1.strip(),
            "ship_line2": sa.line2.strip() if sa.line2 else None,
            "ship_city": sa.city.strip(),
            "ship_state": sa.state.strip(),
            "ship_postal_code": sa.postal_code.strip(),
            "ship_country": sa.country.upper(),
            "ship_phone": sa.phone.strip() if sa.phone else None,
        }
    else:
        raise ValidationDomainError(
            "Provide either address_id or shipping_address.", code="missing_shipping_address"
        )

    cart = cart_repo.get_cart_by_user_id(db, user.id)
    if not cart or not cart.items:
        raise ValidationDomainError("Your cart is empty.", code="empty_cart")

    # Sort items by variant_id to avoid lock deadlocks under concurrent Postgres transactions
    ordered_items = sorted(cart.items, key=lambda ci: ci.variant_id)

    # Recompute authoritative prices strictly from the database
    subtotal_cents = 0
    order_items_data = []
    for ci in ordered_items:
        variant = ci.variant
        product = variant.product if variant else None
        if not variant or not product or not variant.is_active or not product.is_active:
            raise ConflictError(
                "One or more items in your cart are no longer available.",
                code="item_unavailable",
            )
        line_total = variant.price_cents * ci.quantity
        subtotal_cents += line_total

        image_url = variant.image_url
        if not image_url and product.images:
            primary = next((i for i in product.images if i.is_primary), product.images[0])
            image_url = primary.url

        order_items_data.append(
            {
                "product_id": product.id,
                "variant_id": variant.id,
                "product_name": product.name,
                "variant_title": variant.title,
                "sku": variant.sku,
                "image_url": image_url,
                "quantity": ci.quantity,
                "unit_price_cents": variant.price_cents,
                "line_total_cents": line_total,
                "_observed_stock": variant.stock_quantity,
            }
        )

    base_shipping = calculate_shipping_cents(subtotal_cents, payload.shipping_method)
    coupon_code = payload.coupon_code if payload.coupon_code is not None else cart.applied_coupon_code
    coupon_eval = None
    product_discount = 0
    free_shipping = False

    if coupon_code:
        coupon_eval = coupon_service.evaluate_coupon(
            db,
            code=coupon_code,
            subtotal_cents=subtotal_cents,
            shipping_cents=base_shipping,
            user_id=user.id,
            for_update=False,
        )
        if not coupon_eval.valid:
            raise ConflictError(coupon_eval.message, code="invalid_coupon")
        product_discount = coupon_eval.product_discount_cents
        free_shipping = coupon_eval.free_shipping

    totals = calculate_order_totals(
        subtotal_cents=subtotal_cents,
        shipping_method=payload.shipping_method,
        product_discount_cents=product_discount,
        free_shipping=free_shipping,
    )

    order = Order(
        order_number=_generate_order_number(),
        user_id=user.id,
        status="pending_payment",
        currency="USD",
        subtotal_cents=totals["subtotal_cents"],
        discount_cents=totals["discount_cents"],
        shipping_cents=totals["shipping_cents"],
        tax_cents=totals["tax_cents"],
        total_cents=totals["total_cents"],
        coupon_id=coupon_eval.coupon.id if (coupon_eval and coupon_eval.coupon) else None,
        coupon_code=coupon_eval.code if (coupon_eval and coupon_eval.valid) else None,
        shipping_method=payload.shipping_method,
        customer_note=payload.customer_note.strip() if payload.customer_note else None,
        idempotency_key=idempotency_key,
        **ship_fields,
    )
    db.add(order)
    db.flush()

    for data in order_items_data:
        observed_stock = data.pop("_observed_stock")
        inventory_service.decrement_stock_for_order(
            db,
            variant_id=data["variant_id"],
            quantity=data["quantity"],
            order_id=order.id,
            actor_user_id=user.id,
            observed_stock=observed_stock,
        )
        db.add(OrderItem(order_id=order.id, **data))

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=None,
            to_status="pending_payment",
            actor_user_id=user.id,
            note="Order created from checkout",
        )
    )

    payment = None
    message = "Order created and awaiting payment."
    if payload.process_payment_immediately:
        payment = payment_service.create_and_process_payment(
            db,
            order=order,
            outcome=payload.payment_outcome,
            card_last4=payload.card_last4,
            idempotency_key=idempotency_key,
        )
        if payment.status == "succeeded":
            message = "Order confirmed and simulated payment succeeded."
        elif payment.status == "pending":
            message = "Order placed. Payment is pending confirmation."
        else:
            message = payment.failure_message or "Order created, but payment was declined."

    # Clear cart once order is committed
    for ci in list(cart.items):
        db.delete(ci)
    cart.applied_coupon_code = None

    db.commit()
    full_order = order_repo.get_order_by_id(db, order.id)
    assert full_order is not None
    return CheckoutResponse(
        order=serialize_order_detail(full_order),
        payment=PaymentOut.model_validate(payment) if payment else None,
        payment_status=payment.status if payment else None,
        message=message,
    )


def list_customer_orders(
    db: Session, *, user: User, status: str | None = None, page: int = 1, page_size: int = 10
) -> PaginatedResponse[OrderSummaryOut]:
    orders, total = order_repo.list_orders(
        db, user_id=user.id, status=status, page=page, page_size=page_size
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    return PaginatedResponse(
        items=[serialize_order_summary(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def get_order_detail_for_user(db: Session, *, order_id: str, user: User) -> OrderDetailOut:
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        raise NotFoundError("Order not found")
    return serialize_order_detail(order)


def cancel_customer_order(
    db: Session, *, order_id: str, user: User, reason: str | None = None
) -> OrderDetailOut:
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        raise NotFoundError("Order not found")
    if order.user_id != user.id and user.role != "admin":
        raise ForbiddenError("You do not have permission to cancel this order.")
    if order.status not in ("pending_payment", "payment_processing", "paid"):
        raise InvalidStateTransitionError("order", order.status, "cancelled")

    _apply_order_status_change(
        db,
        order=order,
        target_status="cancelled",
        actor_user_id=user.id,
        note=reason or "Cancelled by customer",
    )
    db.commit()
    refreshed = order_repo.get_order_by_id(db, order.id)
    assert refreshed is not None
    return serialize_order_detail(refreshed)


def create_return_request(
    db: Session, *, order_id: str, user: User, payload: ReturnRequestCreate
) -> ReturnRequestOut:
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        raise NotFoundError("Order not found")
    if order.user_id != user.id:
        raise ForbiddenError("You do not have permission to access this order.")

    if payload.request_type == "cancellation" and order.status not in (
        "pending_payment",
        "payment_processing",
        "paid",
        "processing",
    ):
        raise ConflictError("This order can no longer be cancelled.")
    if payload.request_type == "return" and order.status not in ("shipped", "delivered"):
        raise ConflictError("Return requests are only eligible for shipped or delivered orders.")

    existing_open = (
        db.execute(
            select(ReturnRequest).where(
                ReturnRequest.order_id == order.id, ReturnRequest.status == "requested"
            )
        )
        .scalars()
        .first()
    )
    if existing_open:
        raise ConflictError("An open request already exists for this order.")

    req = ReturnRequest(
        order_id=order.id,
        user_id=user.id,
        request_type=payload.request_type,
        status="requested",
        reason=payload.reason.strip(),
        refund_amount_cents=order.total_cents,
        restock_items=True,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return ReturnRequestOut.model_validate(req)


def _apply_order_status_change(
    db: Session,
    *,
    order: Order,
    target_status: str,
    actor_user_id: str | None,
    note: str | None = None,
    tracking_carrier: str | None = None,
    tracking_number: str | None = None,
) -> None:
    if target_status == order.status:
        return
    allowed = ALLOWED_ORDER_TRANSITIONS.get(order.status, set())
    if target_status not in allowed:
        raise InvalidStateTransitionError("order", order.status, target_status)

    prev = order.status
    order.status = target_status
    now = datetime.now(timezone.utc)

    if tracking_carrier is not None:
        order.tracking_carrier = tracking_carrier
    if tracking_number is not None:
        order.tracking_number = tracking_number

    if target_status == "paid" and not order.paid_at:
        order.paid_at = now
    elif target_status == "shipped":
        order.shipped_at = now
    elif target_status == "delivered":
        order.delivered_at = now
    elif target_status == "cancelled":
        order.cancelled_at = now
        if not inventory_service.has_order_been_restocked(db, order.id):
            for item in order.items:
                if item.variant_id:
                    inventory_service.restock_variant(
                        db,
                        variant_id=item.variant_id,
                        quantity=item.quantity,
                        reason="cancel_restock",
                        reference_type="order",
                        reference_id=order.id,
                        actor_user_id=actor_user_id,
                        note=f"Restocked due to cancellation of {order.order_number}",
                    )
    elif target_status == "refunded":
        order.refunded_at = now
        for item in order.items:
            if item.variant_id:
                inventory_service.restock_variant(
                    db,
                    variant_id=item.variant_id,
                    quantity=item.quantity,
                    reason="return_restock",
                    reference_type="order",
                    reference_id=order.id,
                    actor_user_id=actor_user_id,
                    note=f"Restocked due to refund of {order.order_number}",
                )
        for payment in order.payments:
            if payment.status == "succeeded":
                payment.status = "refunded"

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=prev,
            to_status=target_status,
            actor_user_id=actor_user_id,
            note=note,
        )
    )


def admin_update_order_status(
    db: Session, *, order_id: str, admin: User, payload: AdminOrderStatusUpdate
) -> OrderDetailOut:
    order = order_repo.get_order_by_id(db, order_id)
    if not order:
        raise NotFoundError("Order not found")
    _apply_order_status_change(
        db,
        order=order,
        target_status=payload.status,
        actor_user_id=admin.id,
        note=payload.note,
        tracking_carrier=payload.tracking_carrier,
        tracking_number=payload.tracking_number,
    )
    db.commit()
    refreshed = order_repo.get_order_by_id(db, order.id)
    assert refreshed is not None
    return serialize_order_detail(refreshed)


def admin_resolve_return_request(
    db: Session, *, return_id: str, admin: User, payload: AdminReturnResolveRequest
) -> ReturnRequestOut:
    req = db.get(ReturnRequest, return_id)
    if not req:
        raise NotFoundError("Return request not found")
    order = order_repo.get_order_by_id(db, req.order_id)
    if not order:
        raise NotFoundError("Associated order not found")

    req.status = payload.status
    req.admin_note = payload.admin_note
    if payload.refund_amount_cents is not None:
        req.refund_amount_cents = min(payload.refund_amount_cents, order.total_cents)
    if payload.restock_items is not None:
        req.restock_items = payload.restock_items
    req.resolved_by_user_id = admin.id
    req.resolved_at = datetime.now(timezone.utc)

    if payload.status == "completed":
        target = "cancelled" if req.request_type == "cancellation" and order.status in ("pending_payment", "payment_processing") else "refunded"
        if target in ALLOWED_ORDER_TRANSITIONS.get(order.status, set()):
            _apply_order_status_change(
                db,
                order=order,
                target_status=target,
                actor_user_id=admin.id,
                note=f"Resolved {req.request_type} request {req.id}",
            )

    db.commit()
    db.refresh(req)
    return ReturnRequestOut.model_validate(req)
