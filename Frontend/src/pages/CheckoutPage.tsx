import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { CreditCard, Lock, ShieldAlert, Truck } from "lucide-react";
import { authApi } from "../api/auth";
import { ordersApi } from "../api/orders";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import type { Address } from "../types";
import { formatMoney } from "../lib/format";
import { Alert, EmptyState, Spinner } from "../components/ui";

export function CheckoutPage() {
  const { cart, refreshCart, loading: cartLoading } = useCart();
  const { notify } = useToast();
  const navigate = useNavigate();

  const [addresses, setAddresses] = useState<Address[]>([]);
  const [selectedAddressId, setSelectedAddressId] = useState<string>("new");
  const [shippingMethod, setShippingMethod] = useState<"standard" | "express">("standard");
  const [couponCode, setCouponCode] = useState("");
  const [customerNote, setCustomerNote] = useState("");
  const [paymentOutcome, setPaymentOutcome] = useState<"succeed" | "fail" | "pending">("succeed");
  const [cardLast4, setCardLast4] = useState("4242");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loadingAddr, setLoadingAddr] = useState(true);
  const [quote, setQuote] = useState<{
    subtotal_cents: number;
    discount_cents: number;
    shipping_cents: number;
    tax_cents: number;
    total_cents: number;
    coupon_message?: string | null;
  } | null>(null);

  const idempotencyKeyRef = useRef<string>(
    typeof crypto !== "undefined" && crypto.randomUUID
      ? `chk-${crypto.randomUUID()}`
      : `chk-${Date.now()}-${Math.random().toString(16).slice(2)}`,
  );

  const [newAddress, setNewAddress] = useState({
    recipient_name: "",
    line1: "",
    line2: "",
    city: "",
    state: "",
    postal_code: "",
    country: "US",
    phone: "",
  });

  useEffect(() => {
    authApi
      .listAddresses()
      .then((list) => {
        setAddresses(list);
        if (list.length > 0) {
          const def = list.find((a) => a.is_default) || list[0];
          setSelectedAddressId(def.id);
        }
      })
      .finally(() => setLoadingAddr(false));
  }, []);

  useEffect(() => {
    if (cart?.applied_coupon_code) {
      setCouponCode(cart.applied_coupon_code);
    }
  }, [cart?.applied_coupon_code]);

  useEffect(() => {
    if (!cart || cart.items.length === 0) return;
    ordersApi
      .quote({
        shipping_method: shippingMethod,
        coupon_code: couponCode.trim() || undefined,
      })
      .then(setQuote)
      .catch(() => setQuote(null));
  }, [cart, shippingMethod, couponCode]);

  if (cartLoading || loadingAddr) return <Spinner label="Preparing checkout..." />;

  if (!cart || cart.items.length === 0) {
    return (
      <div className="container-page py-16">
        <EmptyState
          title="Nothing to check out"
          description="Your cart is empty. Add products before starting checkout."
          action={<Link to="/products" className="btn-primary">Shop Catalog</Link>}
        />
      </div>
    );
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      const payload =
        selectedAddressId !== "new"
          ? {
              address_id: selectedAddressId,
              shipping_method: shippingMethod,
              coupon_code: couponCode.trim() || null,
              customer_note: customerNote.trim() || null,
              payment_outcome: paymentOutcome,
              card_last4: cardLast4,
            }
          : {
              shipping_address: {
                recipient_name: newAddress.recipient_name,
                line1: newAddress.line1,
                line2: newAddress.line2 || null,
                city: newAddress.city,
                state: newAddress.state,
                postal_code: newAddress.postal_code,
                country: newAddress.country,
                phone: newAddress.phone || null,
              },
              shipping_method: shippingMethod,
              coupon_code: couponCode.trim() || null,
              customer_note: customerNote.trim() || null,
              payment_outcome: paymentOutcome,
              card_last4: cardLast4,
            };

      const submissionKey =
        typeof crypto !== "undefined" && crypto.randomUUID
          ? `chk-${crypto.randomUUID()}`
          : idempotencyKeyRef.current;
      const res = await ordersApi.checkout(payload, submissionKey);
      await refreshCart();
      notify(res.message, "success");
      navigate(`/orders/${res.order.id}/confirmation`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Checkout failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const displayTotals = quote || {
    subtotal_cents: cart.subtotal_cents,
    discount_cents: cart.discount_cents,
    shipping_cents: cart.shipping_cents,
    tax_cents: cart.tax_cents,
    total_cents: cart.total_cents,
  };

  return (
    <div className="container-page py-10">
      <div className="mb-6">
        <h1 className="font-display text-3xl font-bold text-stone-900">Checkout</h1>
        <p className="mt-1 text-sm text-stone-500">
          Totals are recalculated and verified securely by the server.
        </p>
      </div>

      {error && (
        <div className="mb-6">
          <Alert variant="error" title="Checkout issue">{error}</Alert>
        </div>
      )}

      <form onSubmit={handleSubmit} className="grid gap-8 lg:grid-cols-[1fr_380px]">
        <div className="space-y-6">
          {/* Shipping Address */}
          <section className="card-surface p-6">
            <h2 className="font-display text-lg font-bold text-stone-900">1. Shipping Address</h2>
            {addresses.length > 0 && (
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {addresses.map((addr) => (
                  <label
                    key={addr.id}
                    className={`cursor-pointer rounded-xl border p-4 text-sm transition ${
                      selectedAddressId === addr.id
                        ? "border-forest-800 bg-forest-800/5 ring-1 ring-forest-800"
                        : "border-stone-200 hover:border-stone-300"
                    }`}
                  >
                    <input
                      type="radio"
                      name="address_choice"
                      checked={selectedAddressId === addr.id}
                      onChange={() => setSelectedAddressId(addr.id)}
                      className="sr-only"
                    />
                    <p className="font-semibold text-stone-900">
                      {addr.label} {addr.is_default && <span className="text-xs font-normal text-forest-700">(Default)</span>}
                    </p>
                    <p className="mt-1 text-stone-600">{addr.recipient_name}</p>
                    <p className="text-stone-600">{addr.line1}{addr.line2 ? `, ${addr.line2}` : ""}</p>
                    <p className="text-stone-600">{addr.city}, {addr.state} {addr.postal_code}</p>
                  </label>
                ))}
                <label
                  className={`flex cursor-pointer items-center justify-center rounded-xl border border-dashed p-4 text-sm font-semibold transition ${
                    selectedAddressId === "new"
                      ? "border-forest-800 bg-forest-800/5 text-forest-900"
                      : "border-stone-300 text-stone-600 hover:border-stone-400"
                  }`}
                >
                  <input
                    type="radio"
                    name="address_choice"
                    checked={selectedAddressId === "new"}
                    onChange={() => setSelectedAddressId("new")}
                    className="sr-only"
                  />
                  + Use a different address
                </label>
              </div>
            )}

            {selectedAddressId === "new" && (
              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                <div className="sm:col-span-2">
                  <label className="label-text" htmlFor="ship-name">Recipient Full Name</label>
                  <input
                    id="ship-name"
                    required
                    value={newAddress.recipient_name}
                    onChange={(e) => setNewAddress({ ...newAddress, recipient_name: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text" htmlFor="ship-line1">Address Line 1</label>
                  <input
                    id="ship-line1"
                    required
                    value={newAddress.line1}
                    onChange={(e) => setNewAddress({ ...newAddress, line1: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text" htmlFor="ship-line2">Apartment / Suite (Optional)</label>
                  <input
                    id="ship-line2"
                    value={newAddress.line2}
                    onChange={(e) => setNewAddress({ ...newAddress, line2: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="label-text" htmlFor="ship-city">City</label>
                  <input
                    id="ship-city"
                    required
                    value={newAddress.city}
                    onChange={(e) => setNewAddress({ ...newAddress, city: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="label-text" htmlFor="ship-state">State / Province</label>
                  <input
                    id="ship-state"
                    required
                    value={newAddress.state}
                    onChange={(e) => setNewAddress({ ...newAddress, state: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="label-text" htmlFor="ship-zip">Postal Code</label>
                  <input
                    id="ship-zip"
                    required
                    value={newAddress.postal_code}
                    onChange={(e) => setNewAddress({ ...newAddress, postal_code: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="label-text" htmlFor="ship-phone">Phone (Optional)</label>
                  <input
                    id="ship-phone"
                    value={newAddress.phone}
                    onChange={(e) => setNewAddress({ ...newAddress, phone: e.target.value })}
                    className="input-field"
                  />
                </div>
              </div>
            )}
          </section>

          {/* Shipping Method */}
          <section className="card-surface p-6">
            <h2 className="flex items-center gap-2 font-display text-lg font-bold text-stone-900">
              <Truck className="h-5 w-5 text-forest-700" />
              2. Shipping Method
            </h2>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <label
                className={`cursor-pointer rounded-xl border p-4 text-sm ${
                  shippingMethod === "standard"
                    ? "border-forest-800 bg-forest-800/5 ring-1 ring-forest-800"
                    : "border-stone-200"
                }`}
              >
                <input
                  type="radio"
                  name="shipping_method"
                  checked={shippingMethod === "standard"}
                  onChange={() => setShippingMethod("standard")}
                  className="sr-only"
                />
                <div className="flex justify-between font-semibold text-stone-900">
                  <span>Standard Ground</span>
                  <span>{cart.subtotal_cents >= cart.free_shipping_threshold_cents ? "Free" : "$8.95"}</span>
                </div>
                <p className="mt-1 text-xs text-stone-500">4–6 business days · Free over $75</p>
              </label>

              <label
                className={`cursor-pointer rounded-xl border p-4 text-sm ${
                  shippingMethod === "express"
                    ? "border-forest-800 bg-forest-800/5 ring-1 ring-forest-800"
                    : "border-stone-200"
                }`}
              >
                <input
                  type="radio"
                  name="shipping_method"
                  checked={shippingMethod === "express"}
                  onChange={() => setShippingMethod("express")}
                  className="sr-only"
                />
                <div className="flex justify-between font-semibold text-stone-900">
                  <span>Express Air</span>
                  <span>$19.95</span>
                </div>
                <p className="mt-1 text-xs text-stone-500">1–2 business days</p>
              </label>
            </div>
          </section>

          {/* Simulated Payment */}
          <section className="card-surface p-6">
            <h2 className="flex items-center gap-2 font-display text-lg font-bold text-stone-900">
              <CreditCard className="h-5 w-5 text-forest-700" />
              3. Payment (Local Simulation)
            </h2>
            <div className="mt-3 flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
              <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
              <p>
                <strong>Simulated Test Payment — No real charge occurs.</strong> Choose a simulated
                gateway outcome below to test normal, declined, and pending webhook flows.
              </p>
            </div>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="label-text" htmlFor="pay-outcome">Simulated Gateway Outcome</label>
                <select
                  id="pay-outcome"
                  value={paymentOutcome}
                  onChange={(e) => {
                    const val = e.target.value as "succeed" | "fail" | "pending";
                    setPaymentOutcome(val);
                    setCardLast4(val === "fail" ? "0002" : val === "pending" ? "0001" : "4242");
                  }}
                  className="input-field"
                >
                  <option value="succeed">Approve immediately (test card •••• 4242)</option>
                  <option value="fail">Decline payment (test card •••• 0002)</option>
                  <option value="pending">Pending / async webhook (test card •••• 0001)</option>
                </select>
              </div>
              <div>
                <label className="label-text" htmlFor="coupon-checkout">Promo Code</label>
                <input
                  id="coupon-checkout"
                  type="text"
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value)}
                  placeholder="Optional code"
                  className="input-field uppercase"
                />
              </div>
            </div>

            <div className="mt-4">
              <label className="label-text" htmlFor="customer-note">Delivery Note (Optional)</label>
              <textarea
                id="customer-note"
                rows={2}
                value={customerNote}
                onChange={(e) => setCustomerNote(e.target.value)}
                placeholder="Gate code or drop-off instructions..."
                className="input-field"
              />
            </div>
          </section>
        </div>

        {/* Order Summary */}
        <aside className="card-surface h-fit p-6">
          <h2 className="font-display text-lg font-bold text-stone-900">Order Summary</h2>
          <ul className="mt-4 divide-y divide-stone-100">
            {cart.items.map((item) => (
              <li key={item.id} className="flex items-center gap-3 py-3 text-sm">
                <img
                  src={item.image_url || "/images/hero-kestrel.svg"}
                  alt={item.product_name}
                  className="h-14 w-14 rounded-lg border border-stone-200 bg-sand-100 object-cover"
                />
                <div className="min-w-0 flex-1">
                  <p className="truncate font-semibold text-stone-900">{item.product_name}</p>
                  <p className="text-xs text-stone-500">
                    {item.variant_title} × {item.quantity}
                  </p>
                </div>
                <span className="font-semibold text-stone-900">{formatMoney(item.line_total_cents)}</span>
              </li>
            ))}
          </ul>

          <dl className="mt-4 space-y-2 border-t border-stone-200 pt-4 text-sm">
            <div className="flex justify-between">
              <dt className="text-stone-600">Subtotal</dt>
              <dd>{formatMoney(displayTotals.subtotal_cents)}</dd>
            </div>
            {displayTotals.discount_cents > 0 && (
              <div className="flex justify-between text-emerald-700">
                <dt>Discount</dt>
                <dd>-{formatMoney(displayTotals.discount_cents)}</dd>
              </div>
            )}
            <div className="flex justify-between">
              <dt className="text-stone-600">Shipping</dt>
              <dd>{displayTotals.shipping_cents === 0 ? "Free" : formatMoney(displayTotals.shipping_cents)}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-stone-600">Tax</dt>
              <dd>{formatMoney(displayTotals.tax_cents)}</dd>
            </div>
            <div className="flex justify-between border-t border-stone-200 pt-3 text-base font-bold text-stone-900">
              <dt>Total</dt>
              <dd>{formatMoney(displayTotals.total_cents)}</dd>
            </div>
          </dl>

          <button
            type="submit"
            disabled={submitting}
            className="btn-primary mt-6 w-full py-3"
            data-testid="place-order-button"
          >
            <Lock className="h-4 w-4" />
            {submitting ? "Placing Order..." : `Place Simulated Order · ${formatMoney(displayTotals.total_cents)}`}
          </button>
        </aside>
      </form>
    </div>
  );
}
