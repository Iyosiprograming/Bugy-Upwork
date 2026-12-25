from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ConflictError, InsufficientStockError, NotFoundError, ValidationDomainError
from app.models.cart import Cart, CartItem
from app.models.catalog import ProductVariant
from app.repositories import cart_repo
from app.schemas.cart import CartItemOut, CartOut
from app.security import generate_guest_token
from app.services import coupon_service
from app.services.pricing_service import calculate_order_totals, calculate_shipping_cents


def get_or_create_cart(
    db: Session,
    *,
    user_id: str | None = None,
    guest_token: str | None = None,
    create: bool = True,
) -> Cart | None:
    if user_id:
        cart = cart_repo.get_cart_by_user_id(db, user_id)
        if not cart and create:
            cart = Cart(user_id=user_id)
            db.add(cart)
            db.commit()
            cart = cart_repo.get_cart_by_user_id(db, user_id)
        return cart

    if guest_token:
        cart = cart_repo.get_cart_by_guest_token(db, guest_token)
        if cart:
            return cart
    if not create:
        return None
    token = guest_token or generate_guest_token()
    cart = Cart(guest_token=token)
    db.add(cart)
    db.commit()
    return cart_repo.get_cart_by_guest_token(db, token)


def serialize_cart(db: Session, cart: Cart | None, shipping_method: str = "standard") -> CartOut:
    if not cart:
        totals = calculate_order_totals(subtotal_cents=0, shipping_method=shipping_method)
        return CartOut(
            id="",
            guest_token=None,
            item_count=0,
            subtotal_cents=0,
            discount_cents=0,
            shipping_cents=0,
            tax_cents=0,
            total_cents=0,
            free_shipping_threshold_cents=totals["free_shipping_threshold_cents"],
            amount_to_free_shipping_cents=totals["amount_to_free_shipping_cents"],
            items=[],
        )

    items_out: list[CartItemOut] = []
    subtotal_cents = 0
    item_count = 0
    has_availability_issues = False
    has_price_changes = False

    for ci in cart.items:
        variant = ci.variant
        product = variant.product if variant else None
        if not variant or not product:
            continue

        unit_price = variant.price_cents
        price_changed = unit_price != ci.unit_price_cents_snapshot
        if price_changed:
            has_price_changes = True

        issue = None
        is_available = True
        if not product.is_active or not variant.is_active:
            is_available = False
            issue = "This product is no longer available."
            has_availability_issues = True
        elif variant.stock_quantity == 0:
            is_available = False
            issue = "Out of stock."
            has_availability_issues = True
        elif variant.stock_quantity < ci.quantity:
            is_available = False
            issue = f"Only {variant.stock_quantity} left in stock."
            has_availability_issues = True

        line_total = unit_price * ci.quantity
        subtotal_cents += line_total
        item_count += ci.quantity

        image_url = variant.image_url
        if not image_url and product.images:
            primary = next((i for i in product.images if i.is_primary), product.images[0])
            image_url = primary.url

        items_out.append(
            CartItemOut(
                id=ci.id,
                variant_id=variant.id,
                product_id=product.id,
                product_name=product.name,
                product_slug=product.slug,
                variant_title=variant.title,
                sku=variant.sku,
                color=variant.color,
                size=variant.size,
                image_url=image_url,
                quantity=ci.quantity,
                unit_price_cents=unit_price,
                previous_unit_price_cents=ci.unit_price_cents_snapshot,
                price_changed=price_changed,
                line_total_cents=line_total,
                stock_quantity=variant.stock_quantity,
                is_available=is_available,
                availability_issue=issue,
            )
        )

    base_shipping = calculate_shipping_cents(subtotal_cents, shipping_method)
    product_discount = 0
    free_shipping = False
    coupon_message = None
    coupon_valid = False
    coupon_discount_type = None
    coupon_min_order_cents = None

    if cart.applied_coupon_code:
        evaluation = coupon_service.evaluate_coupon(
            db,
            code=cart.applied_coupon_code,
            subtotal_cents=subtotal_cents,
            shipping_cents=base_shipping,
            user_id=cart.user_id,
        )
        coupon_valid = evaluation.valid
        coupon_message = evaluation.message
        if evaluation.coupon:
            coupon_discount_type = evaluation.coupon.discount_type
            coupon_min_order_cents = evaluation.coupon.min_order_cents
        if evaluation.valid:
            product_discount = evaluation.product_discount_cents
            free_shipping = evaluation.free_shipping

    totals = calculate_order_totals(
        subtotal_cents=subtotal_cents,
        shipping_method=shipping_method,
        product_discount_cents=product_discount,
        free_shipping=free_shipping,
    )

    return CartOut(
        id=cart.id,
        guest_token=cart.guest_token,
        item_count=item_count,
        subtotal_cents=totals["subtotal_cents"],
        discount_cents=totals["discount_cents"],
        shipping_cents=totals["shipping_cents"],
        tax_cents=totals["tax_cents"],
        total_cents=totals["total_cents"],
        free_shipping_threshold_cents=totals["free_shipping_threshold_cents"],
        amount_to_free_shipping_cents=totals["amount_to_free_shipping_cents"],
        applied_coupon_code=cart.applied_coupon_code,
        coupon_discount_type=coupon_discount_type,
        coupon_message=coupon_message,
        coupon_valid=coupon_valid,
        coupon_min_order_cents=coupon_min_order_cents,
        has_availability_issues=has_availability_issues,
        has_price_changes=has_price_changes,
        items=items_out,
    )


def add_item_to_cart(
    db: Session,
    *,
    variant_id: str,
    quantity: int,
    user_id: str | None = None,
    guest_token: str | None = None,
) -> CartOut:
    variant = db.get(ProductVariant, variant_id)
    if not variant or not variant.is_active or not variant.product.is_active:
        raise NotFoundError("Product variant is unavailable", code="variant_unavailable")

    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=True)
    assert cart is not None

    existing = (
        db.execute(
            select(CartItem).where(CartItem.cart_id == cart.id, CartItem.variant_id == variant_id)
        )
        .scalars()
        .first()
    )
    new_qty = (existing.quantity if existing else 0) + quantity
    if new_qty > variant.stock_quantity:
        raise InsufficientStockError(
            sku=variant.sku, available=variant.stock_quantity, requested=new_qty
        )

    if existing:
        existing.quantity = new_qty
        existing.unit_price_cents_snapshot = variant.price_cents
    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                variant_id=variant.id,
                quantity=quantity,
                unit_price_cents_snapshot=variant.price_cents,
            )
        )

    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def update_cart_item(
    db: Session,
    *,
    item_id: str,
    quantity: int,
    user_id: str | None = None,
    guest_token: str | None = None,
) -> CartOut:
    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=False)
    if not cart:
        raise NotFoundError("Cart not found")

    item = (
        db.execute(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
        .scalars()
        .first()
    )
    if not item:
        raise NotFoundError("Cart item not found")

    variant = db.get(ProductVariant, item.variant_id)
    if not variant or not variant.is_active:
        raise NotFoundError("Product variant is no longer available")
    if quantity > variant.stock_quantity:
        raise InsufficientStockError(
            sku=variant.sku, available=variant.stock_quantity, requested=quantity
        )

    item.quantity = quantity
    item.unit_price_cents_snapshot = variant.price_cents
    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def remove_cart_item(
    db: Session,
    *,
    item_id: str,
    user_id: str | None = None,
    guest_token: str | None = None,
) -> CartOut:
    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=False)
    if not cart:
        raise NotFoundError("Cart not found")
    item = (
        db.execute(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
        .scalars()
        .first()
    )
    if not item:
        raise NotFoundError("Cart item not found")
    db.delete(item)
    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def clear_cart(db: Session, *, user_id: str | None = None, guest_token: str | None = None) -> CartOut:
    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=False)
    if not cart:
        return serialize_cart(db, None)
    for item in list(cart.items):
        db.delete(item)
    cart.applied_coupon_code = None
    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def apply_coupon_to_cart(
    db: Session,
    *,
    code: str,
    user_id: str | None = None,
    guest_token: str | None = None,
) -> CartOut:
    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=False)
    if not cart or not cart.items:
        raise ValidationDomainError("Add items to your cart before applying a coupon.")

    subtotal = sum(ci.variant.price_cents * ci.quantity for ci in cart.items if ci.variant)
    shipping = calculate_shipping_cents(subtotal, "standard")
    evaluation = coupon_service.evaluate_coupon(
        db, code=code, subtotal_cents=subtotal, shipping_cents=shipping, user_id=user_id
    )
    if not evaluation.valid:
        raise ConflictError(evaluation.message, code="invalid_coupon")

    cart.applied_coupon_code = evaluation.code
    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def remove_coupon_from_cart(
    db: Session, *, user_id: str | None = None, guest_token: str | None = None
) -> CartOut:
    cart = get_or_create_cart(db, user_id=user_id, guest_token=guest_token, create=False)
    if not cart:
        return serialize_cart(db, None)
    cart.applied_coupon_code = None
    db.commit()
    refreshed = cart_repo.get_cart_by_id(db, cart.id)
    return serialize_cart(db, refreshed)


def merge_guest_cart_into_user_cart(db: Session, guest_token: str, user_id: str) -> Cart | None:
    guest_cart = cart_repo.get_cart_by_guest_token(db, guest_token)
    if not guest_cart:
        return cart_repo.get_cart_by_user_id(db, user_id)

    user_cart = cart_repo.get_cart_by_user_id(db, user_id)
    if not user_cart:
        user_cart = Cart(user_id=user_id)
        db.add(user_cart)
        db.flush()

    existing_by_variant = {ci.variant_id: ci for ci in user_cart.items}
    for guest_item in list(guest_cart.items):
        variant = guest_item.variant
        if not variant or not variant.is_active or variant.stock_quantity <= 0:
            continue
        if guest_item.variant_id in existing_by_variant:
            target = existing_by_variant[guest_item.variant_id]
            target.quantity = min(variant.stock_quantity, guest_item.quantity)
            target.unit_price_cents_snapshot = variant.price_cents
        else:
            db.add(
                CartItem(
                    cart_id=user_cart.id,
                    variant_id=guest_item.variant_id,
                    quantity=min(variant.stock_quantity, guest_item.quantity),
                    unit_price_cents_snapshot=variant.price_cents,
                )
            )

    if not user_cart.applied_coupon_code and guest_cart.applied_coupon_code:
        user_cart.applied_coupon_code = guest_cart.applied_coupon_code

    db.delete(guest_cart)
    db.flush()
    return user_cart
