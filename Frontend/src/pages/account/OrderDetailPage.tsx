import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, CreditCard, RotateCcw, Truck } from "lucide-react";
import { ordersApi } from "../../api/orders";
import type { OrderDetail } from "../../types";
import { formatDateTime, formatMoney, ORDER_STATUS_LABELS } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Alert, Spinner } from "../../components/ui";
import { OrderStatusBadge } from "../../components/order/OrderStatusBadge";

export function OrderDetailPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const { notify } = useToast();
  const [order, setOrder] = useState<OrderDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionBusy, setActionBusy] = useState(false);

  const [returnReason, setReturnReason] = useState("");
  const [showReturnForm, setShowReturnForm] = useState(false);

  const load = () => {
    if (!orderId) return;
    setLoading(true);
    ordersApi
      .getOrder(orderId)
      .then(setOrder)
      .catch((err) => setError(err instanceof Error ? err.message : "Order not found."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [orderId]);

  if (loading) return <Spinner label="Loading order details..." />;
  if (error || !order) return <Alert variant="error">{error || "Order not found."}</Alert>;

  const canCancel = ["pending_payment", "payment_processing", "paid"].includes(order.status);
  const canRetryPayment = ["pending_payment", "payment_processing"].includes(order.status);
  const canRequestReturn =
    ["shipped", "delivered"].includes(order.status) &&
    !order.return_requests.some((r) => r.status === "requested");

  const handleCancel = async () => {
    if (!window.confirm("Are you sure you want to cancel this order?")) return;
    setActionBusy(true);
    try {
      const updated = await ordersApi.cancelOrder(order.id, "Cancelled by customer from portal");
      setOrder(updated);
      notify("Order cancelled and stock restocked.", "info");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not cancel order.", "error");
    } finally {
      setActionBusy(false);
    }
  };

  const handleRetryPayment = async () => {
    setActionBusy(true);
    try {
      await ordersApi.retryPayment({ order_id: order.id, outcome: "succeed", card_last4: "4242" });
      notify("Simulated payment succeeded!", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Retry failed.", "error");
    } finally {
      setActionBusy(false);
    }
  };

  const handleReturnSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionBusy(true);
    try {
      await ordersApi.createReturn(order.id, { request_type: "return", reason: returnReason.trim() });
      setReturnReason("");
      setShowReturnForm(false);
      notify("Return request submitted.", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not submit return request.", "error");
    } finally {
      setActionBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link to="/account/orders" className="inline-flex items-center gap-1 text-xs font-semibold text-stone-500 hover:text-stone-900">
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to orders
          </Link>
          <div className="mt-1 flex flex-wrap items-center gap-3">
            <h1 className="font-display text-2xl font-bold font-mono text-stone-900">
              {order.order_number}
            </h1>
            <OrderStatusBadge status={order.status} />
          </div>
          <p className="mt-0.5 text-xs text-stone-500">Placed {formatDateTime(order.created_at)}</p>
        </div>

        <div className="flex flex-wrap gap-2">
          {canRetryPayment && (
            <button type="button" disabled={actionBusy} onClick={handleRetryPayment} className="btn-primary">
              <CreditCard className="h-4 w-4" />
              Retry Payment
            </button>
          )}
          {canCancel && (
            <button type="button" disabled={actionBusy} onClick={handleCancel} className="btn-secondary text-red-700 hover:bg-red-50">
              Cancel Order
            </button>
          )}
          {canRequestReturn && (
            <button type="button" onClick={() => setShowReturnForm((v) => !v)} className="btn-secondary">
              <RotateCcw className="h-4 w-4" />
              Request Return
            </button>
          )}
        </div>
      </div>

      {showReturnForm && (
        <form onSubmit={handleReturnSubmit} className="card-surface space-y-3 p-5">
          <h2 className="font-semibold text-stone-900">Submit Return Request</h2>
          <textarea
            required
            minLength={5}
            rows={3}
            value={returnReason}
            onChange={(e) => setReturnReason(e.target.value)}
            placeholder="Describe why you'd like to return this order..."
            className="input-field"
          />
          <div className="flex gap-2">
            <button type="submit" disabled={actionBusy} className="btn-primary">Submit Request</button>
            <button type="button" onClick={() => setShowReturnForm(false)} className="btn-secondary">Cancel</button>
          </div>
        </form>
      )}

      {order.tracking_number && (
        <Alert variant="info" title={`Shipped via ${order.tracking_carrier || "Carrier"}`}>
          <span className="inline-flex items-center gap-1.5 font-mono text-xs">
            <Truck className="h-3.5 w-3.5" />
            Tracking: {order.tracking_number}
          </span>
        </Alert>
      )}

      <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
        <div className="space-y-6">
          <section className="card-surface p-5">
            <h2 className="font-display text-base font-bold text-stone-900">Items</h2>
            <ul className="mt-3 divide-y divide-stone-100">
              {order.items.map((item) => (
                <li key={item.id} className="flex items-center gap-3.5 py-3 text-sm">
                  <img
                    src={item.image_url || "/images/hero-kestrel.svg"}
                    alt={item.product_name}
                    className="h-16 w-16 rounded-xl border border-stone-200 bg-sand-100 object-cover"
                  />
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-stone-900">{item.product_name}</p>
                    <p className="text-xs text-stone-500">
                      {item.variant_title} · SKU {item.sku} · Qty {item.quantity}
                    </p>
                  </div>
                  <span className="font-semibold text-stone-900">{formatMoney(item.line_total_cents)}</span>
                </li>
              ))}
            </ul>
          </section>

          <section className="card-surface p-5">
            <h2 className="font-display text-base font-bold text-stone-900">Status Timeline</h2>
            <ol className="mt-4 space-y-3 border-l-2 border-stone-200 pl-4 text-sm">
              {order.status_history.map((h) => (
                <li key={h.id} className="relative">
                  <span className="absolute -left-[21px] top-1.5 h-2.5 w-2.5 rounded-full bg-forest-700" />
                  <p className="font-semibold text-stone-900">
                    {ORDER_STATUS_LABELS[h.to_status] || h.to_status}
                  </p>
                  {h.note && <p className="text-xs text-stone-600">{h.note}</p>}
                  <p className="text-[11px] text-stone-400">{formatDateTime(h.created_at)}</p>
                </li>
              ))}
            </ol>
          </section>

          {order.return_requests.length > 0 && (
            <section className="card-surface p-5">
              <h2 className="font-display text-base font-bold text-stone-900">Return Requests</h2>
              <div className="mt-3 space-y-2.5 text-sm">
                {order.return_requests.map((req) => (
                  <div key={req.id} className="rounded-xl border border-stone-200 bg-sand-50 p-3">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold capitalize">{req.request_type}</span>
                      <span className="rounded-full bg-white px-2.5 py-0.5 text-xs font-semibold capitalize border border-stone-200">
                        {req.status}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-stone-600">{req.reason}</p>
                    {req.admin_note && (
                      <p className="mt-1 text-xs font-medium text-forest-800">Response: {req.admin_note}</p>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>

        <div className="space-y-5">
          <section className="card-surface p-5 text-sm">
            <h2 className="font-display text-base font-bold text-stone-900">Summary</h2>
            <dl className="mt-3 space-y-2">
              <div className="flex justify-between"><dt className="text-stone-600">Subtotal</dt><dd>{formatMoney(order.subtotal_cents)}</dd></div>
              {order.discount_cents > 0 && (
                <div className="flex justify-between text-emerald-700">
                  <dt>Discount {order.coupon_code ? `(${order.coupon_code})` : ""}</dt>
                  <dd>-{formatMoney(order.discount_cents)}</dd>
                </div>
              )}
              <div className="flex justify-between"><dt className="text-stone-600">Shipping</dt><dd>{order.shipping_cents === 0 ? "Free" : formatMoney(order.shipping_cents)}</dd></div>
              <div className="flex justify-between"><dt className="text-stone-600">Tax</dt><dd>{formatMoney(order.tax_cents)}</dd></div>
              <div className="flex justify-between border-t border-stone-200 pt-2.5 font-bold text-stone-900">
                <dt>Total</dt><dd>{formatMoney(order.total_cents)}</dd>
              </div>
            </dl>
          </section>

          <section className="card-surface p-5 text-sm">
            <h2 className="font-display text-base font-bold text-stone-900">Shipping Address</h2>
            <p className="mt-2 font-medium text-stone-900">{order.ship_recipient_name}</p>
            <p className="text-stone-600">{order.ship_line1}{order.ship_line2 ? `, ${order.ship_line2}` : ""}</p>
            <p className="text-stone-600">{order.ship_city}, {order.ship_state} {order.ship_postal_code}</p>
            <p className="text-stone-600">{order.ship_country}</p>
          </section>

          <section className="card-surface p-5 text-sm">
            <h2 className="font-display text-base font-bold text-stone-900">Payments</h2>
            <div className="mt-2 space-y-2">
              {order.payments.map((p) => (
                <div key={p.id} className="rounded-lg border border-stone-200 bg-sand-50 p-2.5 text-xs">
                  <div className="flex justify-between font-semibold">
                    <span className="capitalize">{p.status}</span>
                    <span>{formatMoney(p.amount_cents)}</span>
                  </div>
                  <p className="mt-0.5 text-stone-500">
                    {p.is_simulated ? "Simulated" : p.provider} · •••• {p.card_last4 || "—"}
                  </p>
                  {p.failure_message && <p className="mt-1 text-red-700">{p.failure_message}</p>}
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
