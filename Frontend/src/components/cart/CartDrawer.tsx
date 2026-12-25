import { Link } from "react-router-dom";
import { Minus, Plus, ShoppingBag, Trash2, X } from "lucide-react";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";
import { formatMoney } from "../../lib/format";

export function CartDrawer() {
  const { cart, drawerOpen, setDrawerOpen, updateItem, removeItem } = useCart();
  const { notify } = useToast();

  if (!drawerOpen) return null;

  const handleQty = async (itemId: string, nextQty: number) => {
    try {
      if (nextQty <= 0) {
        await removeItem(itemId);
      } else {
        await updateItem(itemId, nextQty);
      }
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not update cart.", "error");
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div
        className="fixed inset-0 bg-stone-950/40 backdrop-blur-[1px]"
        onClick={() => setDrawerOpen(false)}
      />
      <aside
        aria-label="Shopping cart"
        className="relative z-10 flex h-full w-full max-w-md flex-col bg-white shadow-2xl"
      >
        <div className="flex items-center justify-between border-b border-stone-200 px-5 py-4">
          <div className="flex items-center gap-2">
            <ShoppingBag className="h-5 w-5 text-forest-800" />
            <h2 className="font-display text-base font-bold text-stone-900">
              Your Cart ({cart?.item_count ?? 0})
            </h2>
          </div>
          <button
            type="button"
            onClick={() => setDrawerOpen(false)}
            className="rounded-lg p-1.5 text-stone-500 hover:bg-sand-100 hover:text-stone-900"
            aria-label="Close cart"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-4">
          {!cart || cart.items.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center text-center">
              <ShoppingBag className="mb-3 h-10 w-10 text-stone-300" />
              <p className="font-semibold text-stone-800">Your cart is empty</p>
              <p className="mt-1 text-sm text-stone-500">
                Explore everyday packs, desk gear, and camp essentials.
              </p>
              <Link
                to="/products"
                onClick={() => setDrawerOpen(false)}
                className="btn-primary mt-5"
              >
                Shop Catalog
              </Link>
            </div>
          ) : (
            <ul className="divide-y divide-stone-100">
              {cart.items.map((item) => (
                <li key={item.id} className="flex gap-3.5 py-4">
                  <img
                    src={item.image_url || "/images/hero-kestrel.svg"}
                    alt={item.product_name}
                    className="h-20 w-20 shrink-0 rounded-xl border border-stone-200 bg-sand-100 object-cover"
                  />
                  <div className="flex flex-1 flex-col">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <Link
                          to={`/products/${item.product_slug}`}
                          onClick={() => setDrawerOpen(false)}
                          className="text-sm font-semibold text-stone-900 hover:text-forest-700"
                        >
                          {item.product_name}
                        </Link>
                        <p className="text-xs text-stone-500">{item.variant_title}</p>
                      </div>
                      <button
                        type="button"
                        onClick={() => handleQty(item.id, 0)}
                        className="text-stone-400 hover:text-red-600"
                        aria-label={`Remove ${item.product_name}`}
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                    <div className="mt-auto flex items-center justify-between pt-2">
                      <div className="inline-flex items-center rounded-lg border border-stone-200">
                        <button
                          type="button"
                          onClick={() => handleQty(item.id, item.quantity - 1)}
                          className="px-2 py-1 text-stone-600 hover:bg-sand-100"
                          aria-label="Decrease quantity"
                        >
                          <Minus className="h-3.5 w-3.5" />
                        </button>
                        <span className="min-w-[1.75rem] text-center text-xs font-semibold">
                          {item.quantity}
                        </span>
                        <button
                          type="button"
                          onClick={() => handleQty(item.id, item.quantity + 1)}
                          disabled={item.quantity >= item.stock_quantity}
                          className="px-2 py-1 text-stone-600 hover:bg-sand-100 disabled:opacity-30"
                          aria-label="Increase quantity"
                        >
                          <Plus className="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <span className="text-sm font-semibold text-stone-900">
                        {formatMoney(item.line_total_cents)}
                      </span>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        {cart && cart.items.length > 0 && (
          <div className="border-t border-stone-200 bg-sand-50 px-5 py-4">
            <div className="flex items-center justify-between text-sm">
              <span className="text-stone-600">Subtotal</span>
              <span className="font-bold text-stone-900">{formatMoney(cart.subtotal_cents)}</span>
            </div>
            {cart.discount_cents > 0 && (
              <div className="mt-1 flex items-center justify-between text-xs text-emerald-700">
                <span>Discount ({cart.applied_coupon_code})</span>
                <span>-{formatMoney(cart.discount_cents)}</span>
              </div>
            )}
            <p className="mt-1 text-xs text-stone-500">
              {cart.amount_to_free_shipping_cents === 0
                ? "Your order qualifies for free standard shipping."
                : `Add ${formatMoney(cart.amount_to_free_shipping_cents)} more for free standard shipping.`}
            </p>
            <div className="mt-4 grid grid-cols-2 gap-2.5">
              <Link
                to="/cart"
                onClick={() => setDrawerOpen(false)}
                className="btn-secondary w-full"
              >
                View Cart
              </Link>
              <Link
                to="/checkout"
                onClick={() => setDrawerOpen(false)}
                className="btn-primary w-full"
              >
                Checkout
              </Link>
            </div>
          </div>
        )}
      </aside>
    </div>
  );
}
