from decimal import Decimal, ROUND_HALF_UP

from app.config import get_settings


def _round_half_up_cents(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calculate_percentage_cents(amount_cents: int, percent: int) -> int:
    if amount_cents <= 0 or percent <= 0:
        return 0
    return _round_half_up_cents(Decimal(amount_cents) * Decimal(percent) / Decimal(100))


def calculate_tax_cents(taxable_cents: int, tax_rate_bps: int | None = None) -> int:
    if taxable_cents <= 0:
        return 0
    bps = get_settings().tax_rate_bps if tax_rate_bps is None else tax_rate_bps
    return _round_half_up_cents(Decimal(taxable_cents) * Decimal(bps) / Decimal(10000))


def calculate_shipping_cents(subtotal_cents: int, shipping_method: str = "standard") -> int:
    settings = get_settings()
    if subtotal_cents <= 0:
        return 0
    if shipping_method == "express":
        return settings.express_shipping_cents
    if subtotal_cents >= settings.free_shipping_threshold_cents:
        return 0
    return settings.standard_shipping_cents


def calculate_order_totals(
    *,
    subtotal_cents: int,
    shipping_method: str = "standard",
    product_discount_cents: int = 0,
    free_shipping: bool = False,
) -> dict[str, int]:
    settings = get_settings()
    base_shipping = calculate_shipping_cents(subtotal_cents, shipping_method)
    shipping_discount = base_shipping if free_shipping else 0
    effective_shipping = max(0, base_shipping - shipping_discount)

    clamped_product_discount = max(0, min(product_discount_cents, subtotal_cents))
    total_discount = clamped_product_discount + shipping_discount
    taxable_amount = max(0, subtotal_cents - clamped_product_discount)
    tax_cents = calculate_tax_cents(taxable_amount, settings.tax_rate_bps)
    total_cents = max(0, taxable_amount + effective_shipping + tax_cents)

    return {
        "subtotal_cents": subtotal_cents,
        "discount_cents": total_discount,
        "product_discount_cents": clamped_product_discount,
        "shipping_cents": effective_shipping,
        "tax_cents": tax_cents,
        "total_cents": total_cents,
        "free_shipping_threshold_cents": settings.free_shipping_threshold_cents,
        "amount_to_free_shipping_cents": max(0, settings.free_shipping_threshold_cents - subtotal_cents),
    }
