import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Package } from "lucide-react";
import { ordersApi } from "../../api/orders";
import type { OrderSummary } from "../../types";
import { formatDate, formatMoney } from "../../lib/format";
import { EmptyState, Pagination, Spinner } from "../../components/ui";
import { OrderStatusBadge } from "../../components/order/OrderStatusBadge";

export function OrdersPage() {
  const [orders, setOrders] = useState<OrderSummary[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    ordersApi
      .listOrders(page, statusFilter || undefined)
      .then((res) => {
        setOrders(res.items);
        setTotalPages(res.total_pages);
      })
      .finally(() => setLoading(false));
  }, [page, statusFilter]);

  return (
    <div>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h1 className="font-display text-2xl font-bold text-stone-900">Order History</h1>
        <select
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            setPage(1);
          }}
          className="input-field w-auto"
          aria-label="Filter orders by status"
        >
          <option value="">All Statuses</option>
          <option value="pending_payment">Pending Payment</option>
          <option value="payment_processing">Payment Processing</option>
          <option value="paid">Paid</option>
          <option value="processing">Processing</option>
          <option value="shipped">Shipped</option>
          <option value="delivered">Delivered</option>
          <option value="cancelled">Cancelled</option>
          <option value="refunded">Refunded</option>
        </select>
      </div>

      {loading ? (
        <Spinner label="Loading orders..." />
      ) : orders.length === 0 ? (
        <div className="mt-6">
          <EmptyState
            icon={<Package className="h-8 w-8" />}
            title="No orders found"
            description="You haven't placed any matching orders yet."
            action={<Link to="/products" className="btn-primary">Shop Catalog</Link>}
          />
        </div>
      ) : (
        <div className="mt-6 space-y-3">
          {orders.map((order) => (
            <Link
              key={order.id}
              to={`/account/orders/${order.id}`}
              className="card-surface flex flex-col gap-3 p-5 transition hover:border-forest-700/40 hover:shadow-md sm:flex-row sm:items-center sm:justify-between"
            >
              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className="font-mono text-sm font-bold text-stone-900">
                    {order.order_number}
                  </span>
                  <OrderStatusBadge status={order.status} />
                </div>
                <p className="mt-1 text-xs text-stone-500">
                  Placed {formatDate(order.created_at)} · {order.item_count} item
                  {order.item_count === 1 ? "" : "s"}
                  {order.payment_status ? ` · Payment: ${order.payment_status}` : ""}
                </p>
              </div>
              <div className="flex items-center justify-between gap-4 sm:justify-end">
                <span className="font-display text-base font-bold text-stone-900">
                  {formatMoney(order.total_cents)}
                </span>
                <span className="text-xs font-semibold text-forest-800">Details →</span>
              </div>
            </Link>
          ))}
          <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
        </div>
      )}
    </div>
  );
}
