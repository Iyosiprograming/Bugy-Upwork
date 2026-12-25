import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Minus, Plus, ShoppingBag, Tag, Trash2, X } from "lucide-react";
import { cartApi } from "../api/cart";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import type { Cart } from "../types";
import { formatMoney } from "../lib/format";
import { Alert, EmptyState, Spinner } from "../components/ui";

export function CartPage() {
  const { cart: contextCart, loading, applyCoupon, removeCoupon } = useCart();
  const { notify } = useToast();
  const [localCart, setLocalCart] = useState<Cart | null>(contextCart);
  const [cachedDiscountCents, setCachedDiscountCents] = useState<number | null>(null);
  const [couponInput, setCouponInput] = useState("");
  const [applying, setApplying] = useState(false);

  useEffect(() => {
    setLocalCart(contextCart);
    if (contextCart?.applied_coupon_code && contextCart.discount_cents > 0 && cachedDiscountCents === null) {
      setCachedDiscountCents(contextCart.discount_cents);
    }
    if (!contextCart?.applied_coupon_code) {
      setCachedDiscountCents(null);
    }
  }, [contextCart]);

  const cart = localCart;

  if (loading && !cart) return <Spinner label="Loading cart..." />;

  const handleQty = async (itemId: string, nextQty: number) => {
    try {
      const updated =
        nextQty <= 0 ? await cartApi.removeItem(itemId) : await cartApi.updateItem(itemId, nextQty);
      setLocalCart(updated);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not update quantity.", "error");
    }
  };

  const handleApplyCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!couponInput.trim()) return;
    setApplying(true);
    try {
      const updated = await applyCoupon(couponInput.trim());
      setLocalCart(updated);
      setCachedDiscountCents(updated.discount_cents);
      setCouponInput("");
      notify("Coupon applied.", "success");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Invalid coupon code.", "error");
    } finally {
      setApplying(false);
    }
  };

  const handleRemoveCoupon = async () => {
    try {
      const updated = await removeCoupon();
      setLocalCart(updated);
      setCachedDiscountCents(null);
      notify("Coupon removed.", "info");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not remove coupon.", "error");
    }
  };

  const displayedDiscountCents =
    cart?.applied_coupon_code && cachedDiscountCents !== null
      ? cachedDiscountCents
      : (cart?.discount_cents ?? 0);
  const displayedTotalCents = cart
    ? Math.max(0, cart.subtotal_cents - displayedDiscountCents + cart.shipping_cents + cart.tax_cents)
    : 0;

  if (!cart || cart.items.length === 0) {
    return (
      <div className="container-page py-16">
        <EmptyState
          icon={<ShoppingBag className="h-9 w-9" />}
          title="Your shopping cart is empty"
          description="Looks like you haven't added anything yet. Browse our full collection of everyday gear."
          action={
            <Link to="/products" className="btn-primary">
              Browse Products
            </Link>
          }
        />
      </div>
    );
  }

  return (
    <div className="container-page py-10">
      <h1 className="font-display text-3xl font-bold text-stone-900">Shopping Cart</h1>
      <p className="mt-1 text-sm text-stone-500">
        {cart.item_count} item{cart.item_count === 1 ? "" : "s"} in your cart
      </p>

      {cart.has_availability_issues && (
        <div className="mt-5">
          <Alert variant="warning" title="Some items need attention">
            One or more items have limited or unavailable stock. Please update your quantities before checking out.
          </Alert>
        </div>
      )}
      {cart.has_price_changes && (
        <div className="mt-3">
          <Alert variant="info" title="Prices updated">
            One or more item prices changed since you added them. Current catalog prices are shown below.
          </Alert>
        </div>
      )}

      <div className="mt-8 grid gap-8 lg:grid-cols-[1fr_360px]">
        <div className="card-surface divide-y divide-stone-100 p-2 sm:p-4">
          {cart.items.map((item) => (
            <div key={item.id} className="flex gap-4 p-3 sm:p-4">
              <Link to={`/products/${item.product_slug}`} className="shrink-0">
                <img
                  src={item.image_url || "/images/hero-kestrel.svg"}
                  alt={item.product_name}
                  className="h-24 w-24 rounded-xl border border-stone-200 bg-sand-100 object-cover sm:h-28 sm:w-28"
                />
              </Link>
              <div className="flex flex-1 flex-col">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Link
                      to={`/products/${item.product_slug}`}
                      className="font-display text-base font-semibold text-stone-900 hover:text-forest-700"
                    >
                      {item.product_name}
                    </Link>
                    <p className="text-xs text-stone-500">
                      {item.variant_title} · SKU {item.sku}
                    </p>
                    {item.price_changed && (
                      <p className="mt-1 text-xs text-sky-700">
                        Updated from {formatMoney(item.previous_unit_price_cents)} to {formatMoney(item.unit_price_cents)}
                      </p>
                    )}
                    {item.availability_issue && (
                      <p className="mt-1 text-xs font-semibold text-amber-700">{item.availability_issue}</p>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => handleQty(item.id, 0)}
                    className="rounded-lg p-1.5 text-stone-400 hover:bg-red-50 hover:text-red-600"
                    aria-label={`Remove ${item.product_name}`}
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>

                <div className="mt-auto flex flex-wrap items-center justify-between gap-3 pt-4">
                  <div className="inline-flex items-center rounded-xl border border-stone-300 bg-white">
                    <button
                      type="button"
                      onClick={() => handleQty(item.id, item.quantity - 1)}
                      className="px-3 py-1.5 text-stone-600 hover:bg-sand-100"
                      aria-label="Decrease quantity"
                    >
                      <Minus className="h-3.5 w-3.5" />
                    </button>
                    <span className="min-w-[2rem] text-center text-sm font-semibold">
                      {item.quantity}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleQty(item.id, item.quantity + 1)}
                      disabled={item.quantity >= item.stock_quantity}
                      className="px-3 py-1.5 text-stone-600 hover:bg-sand-100 disabled:opacity-40"
                      aria-label="Increase quantity"
                    >
                      <Plus className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-bold text-stone-900">
                      {formatMoney(item.line_total_cents)}
                    </p>
                    <p className="text-[11px] text-stone-500">
                      {formatMoney(item.unit_price_cents)} each
                    </p>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Summary */}
        <aside className="card-surface h-fit p-6">
          <h2 className="font-display text-lg font-bold text-stone-900">Order Summary</h2>

          <form onSubmit={handleApplyCoupon} className="mt-4">
            <label htmlFor="coupon-input" className="label-text">Promo Code</label>
            <div className="flex gap-2">
              <input
                id="coupon-input"
                type="text"
                value={couponInput}
                onChange={(e) => setCouponInput(e.target.value)}
                placeholder="e.g. WELCOME10"
                className="input-field uppercase"
              />
              <button type="submit" disabled={applying} className="btn-secondary shrink-0">
                Apply
              </button>
            </div>
          </form>

          {cart.applied_coupon_code && (
            <div
              className={`mt-3 flex items-center justify-between rounded-xl border px-3 py-2 text-xs ${
                cart.coupon_valid
                  ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                  : "border-amber-200 bg-amber-50 text-amber-800"
              }`}
            >
              <span className="flex items-center gap-1.5">
                <Tag className="h-3.5 w-3.5" />
                <strong>{cart.applied_coupon_code}</strong> — {cart.coupon_message}
              </span>
              <button type="button" onClick={handleRemoveCoupon} aria-label="Remove coupon">
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
          )}

          <dl className="mt-5 space-y-2.5 border-t border-stone-200 pt-4 text-sm">
            <div className="flex justify-between">
              <dt className="text-stone-600">Subtotal</dt>
              <dd className="font-medium text-stone-900" data-testid="cart-subtotal">
                {formatMoney(cart.subtotal_cents)}
              </dd>
            </div>
            {displayedDiscountCents > 0 && (
              <div className="flex justify-between text-emerald-700">
                <dt>Discount</dt>
                <dd className="font-medium" data-testid="cart-discount">
                  -{formatMoney(displayedDiscountCents)}
                </dd>
              </div>
            )}
            <div className="flex justify-between">
              <dt className="text-stone-600">Estimated Shipping</dt>
              <dd className="font-medium text-stone-900">
                {cart.shipping_cents === 0 ? "Free" : formatMoney(cart.shipping_cents)}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-stone-600">Estimated Tax (8.25%)</dt>
              <dd className="font-medium text-stone-900">{formatMoney(cart.tax_cents)}</dd>
            </div>
            <div className="flex justify-between border-t border-stone-200 pt-3 text-base font-bold text-stone-900">
              <dt>Estimated Total</dt>
              <dd data-testid="cart-total">{formatMoney(displayedTotalCents)}</dd>
            </div>
          </dl>

          <Link
            to="/checkout"
            className={`btn-primary mt-6 w-full py-3 ${cart.has_availability_issues ? "pointer-events-none opacity-50" : ""}`}
          >
            Proceed to Checkout
            <ArrowRight className="h-4 w-4" />
          </Link>
          <Link to="/products" className="mt-3 block text-center text-xs font-semibold text-stone-600 hover:text-stone-900">
            Continue Shopping
          </Link>
        </aside>
      </div>
    </div>
  );
}
