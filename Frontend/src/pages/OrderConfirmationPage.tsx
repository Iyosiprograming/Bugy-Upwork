import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { CheckCircle2, Package } from "lucide-react";
import { ordersApi } from "../api/orders";
import type { OrderDetail } from "../types";
import { formatMoney } from "../lib/format";
import { Alert, Spinner } from "../components/ui";
import { OrderStatusBadge } from "../components/order/OrderStatusBadge";

export function OrderConfirmationPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const [order, setOrder] = useState<OrderDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!orderId) return;
    ordersApi
      .getOrder(orderId)
      .then(setOrder)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load order."))
      .finally(() => setLoading(false));
  }, [orderId]);

  if (loading) return <Spinner label="Loading confirmation..." />;
  if (error || !order) {
    return (
      <div className="container-page py-16">
        <Alert variant="error">{error || "Order not found."}</Alert>
      </div>
    );
  }

  return (
    <div className="container-page max-w-2xl py-14">
      <div className="card-surface p-8 text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
          <CheckCircle2 className="h-8 w-8" />
        </div>
        <h1 className="mt-4 font-display text-3xl font-bold text-stone-900">Order Confirmed!</h1>
        <p className="mt-2 text-sm text-stone-600">
          Thank you for your purchase. Order{" "}
          <strong className="font-mono text-stone-900">{order.order_number}</strong> has been received.
        </p>
        <div className="mt-3 flex justify-center">
          <OrderStatusBadge status={order.status} />
        </div>
        <p className="mt-3 text-xs text-amber-800">
          Note: Payment was processed via the local simulated gateway — no real charge was made.
        </p>

        <div className="mt-8 rounded-2xl border border-stone-200 bg-sand-50 p-5 text-left text-sm">
          <div className="flex items-center gap-2 font-semibold text-stone-900">
            <Package className="h-4 w-4 text-forest-700" />
            Items ({order.items.reduce((sum, i) => sum + i.quantity, 0)})
          </div>
          <ul className="mt-3 space-y-2">
            {order.items.map((item) => (
              <li key={item.id} className="flex justify-between">
                <span className="text-stone-700">
                  {item.product_name} ({item.variant_title}) × {item.quantity}
                </span>
                <span className="font-medium text-stone-900">{formatMoney(item.line_total_cents)}</span>
              </li>
            ))}
          </ul>
          <div className="mt-4 flex justify-between border-t border-stone-200 pt-3 font-bold text-stone-900">
            <span>Total</span>
            <span>{formatMoney(order.total_cents)}</span>
          </div>
        </div>

        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <Link to={`/account/orders/${order.id}`} className="btn-primary">
            View Order Details
          </Link>
          <Link to="/products" className="btn-secondary">
            Continue Shopping
          </Link>
        </div>
      </div>
    </div>
  );
}
