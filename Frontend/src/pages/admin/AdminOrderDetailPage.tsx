import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { adminApi } from "../../api/admin";
import type { OrderDetail } from "../../types";
import { formatDateTime, formatMoney, ORDER_STATUS_LABELS } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Alert, Spinner } from "../../components/ui";
import { OrderStatusBadge } from "../../components/order/OrderStatusBadge";

const TRANSITIONS: Record<string, string[]> = {
  pending_payment: ["payment_processing", "paid", "cancelled"],
  payment_processing: ["paid", "pending_payment", "cancelled"],
  paid: ["processing", "cancelled", "refunded"],
  processing: ["shipped", "cancelled", "refunded"],
  shipped: ["delivered", "refunded"],
  delivered: ["refunded"],
  cancelled: ["refunded"],
  refunded: [],
};

export function AdminOrderDetailPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const { notify } = useToast();
  const [order, setOrder] = useState<OrderDetail | null>(null);
  const [targetStatus, setTargetStatus] = useState("");
  const [note, setNote] = useState("");
  const [carrier, setCarrier] = useState("");
  const [tracking, setTracking] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const load = () => {
    if (!orderId) return;
    setLoading(true);
    adminApi
      .getOrder(orderId)
      .then((o) => {
        setOrder(o);
        const next = TRANSITIONS[o.status] || [];
        setTargetStatus(next[0] || "");
        setCarrier(o.tracking_carrier || "");
        setTracking(o.tracking_number || "");
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [orderId]);

  if (loading) return <Spinner />;
  if (!order) return <Alert variant="error">Order not found.</Alert>;

  const nextStatuses = TRANSITIONS[order.status] || [];

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetStatus) return;
    setSaving(true);
    try {
      const updated = await adminApi.updateOrderStatus(order.id, {
        status: targetStatus,
        note: note || undefined,
        tracking_carrier: carrier || undefined,
        tracking_number: tracking || undefined,
      });
      setOrder(updated);
      setNote("");
      notify(`Order moved to ${ORDER_STATUS_LABELS[targetStatus] || targetStatus}.`, "success");
      const next = TRANSITIONS[updated.status] || [];
      setTargetStatus(next[0] || "");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Status update failed.", "error");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <Link to="/admin/orders" className="inline-flex items-center gap-1 text-xs font-semibold text-stone-500 hover:text-stone-900">
          <ArrowLeft className="h-3.5 w-3.5" />
          All orders
        </Link>
        <div className="mt-1 flex flex-wrap items-center gap-3">
          <h1 className="font-display text-2xl font-bold font-mono text-stone-900">{order.order_number}</h1>
          <OrderStatusBadge status={order.status} />
        </div>
        <p className="text-xs text-stone-500">
          Customer: {order.customer_name} ({order.customer_email}) · Placed {formatDateTime(order.created_at)}
        </p>
      </div>

      {nextStatuses.length > 0 && (
        <form onSubmit={handleUpdate} className="card-surface grid gap-4 p-5 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="label-text">Next Status</label>
            <select value={targetStatus} onChange={(e) => setTargetStatus(e.target.value)} className="input-field">
              {nextStatuses.map((s) => (
                <option key={s} value={s}>{ORDER_STATUS_LABELS[s] || s}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label-text">Carrier (optional)</label>
            <input value={carrier} onChange={(e) => setCarrier(e.target.value)} placeholder="UPS / FedEx" className="input-field" />
          </div>
          <div>
            <label className="label-text">Tracking # (optional)</label>
            <input value={tracking} onChange={(e) => setTracking(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="label-text">Note</label>
            <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="Reason / comment" className="input-field" />
          </div>
          <div className="sm:col-span-2 lg:col-span-4">
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? "Updating..." : "Update Order Status"}
            </button>
          </div>
        </form>
      )}

      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        <div className="space-y-6">
          <div className="card-surface p-5">
            <h2 className="font-display text-base font-bold">Order Items</h2>
            <ul className="mt-3 divide-y divide-stone-100 text-sm">
              {order.items.map((item) => (
                <li key={item.id} className="flex items-center justify-between py-3">
                  <div>
                    <p className="font-semibold text-stone-900">{item.product_name} ({item.variant_title})</p>
                    <p className="font-mono text-xs text-stone-500">{item.sku} · Qty {item.quantity}</p>
                  </div>
                  <span className="font-semibold">{formatMoney(item.line_total_cents)}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="card-surface p-5">
            <h2 className="font-display text-base font-bold">Status History</h2>
            <ul className="mt-3 space-y-2 text-xs">
              {order.status_history.map((h) => (
                <li key={h.id} className="flex justify-between rounded-lg bg-sand-50 px-3 py-2">
                  <span>
                    <strong>{ORDER_STATUS_LABELS[h.to_status] || h.to_status}</strong>
                    {h.note ? ` — ${h.note}` : ""}
                  </span>
                  <span className="text-stone-400">{formatDateTime(h.created_at)}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="space-y-5 text-sm">
          <div className="card-surface p-5">
            <h2 className="font-display text-base font-bold">Totals</h2>
            <dl className="mt-3 space-y-1.5">
              <div className="flex justify-between"><dt>Subtotal</dt><dd>{formatMoney(order.subtotal_cents)}</dd></div>
              <div className="flex justify-between text-emerald-700"><dt>Discount</dt><dd>-{formatMoney(order.discount_cents)}</dd></div>
              <div className="flex justify-between"><dt>Shipping</dt><dd>{formatMoney(order.shipping_cents)}</dd></div>
              <div className="flex justify-between"><dt>Tax</dt><dd>{formatMoney(order.tax_cents)}</dd></div>
              <div className="flex justify-between border-t border-stone-200 pt-2 font-bold"><dt>Total</dt><dd>{formatMoney(order.total_cents)}</dd></div>
            </dl>
          </div>
          <div className="card-surface p-5">
            <h2 className="font-display text-base font-bold">Payments</h2>
            {order.payments.map((p) => (
              <div key={p.id} className="mt-2 rounded-lg bg-sand-50 p-2.5 text-xs">
                <p className="font-semibold capitalize">{p.status} · {formatMoney(p.amount_cents)}</p>
                <p className="font-mono text-[11px] text-stone-500">{p.provider_reference}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
