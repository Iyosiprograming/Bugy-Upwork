import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi } from "../../api/admin";
import type { OrderSummary } from "../../types";
import { formatDate, formatMoney } from "../../lib/format";
import { Pagination, Spinner } from "../../components/ui";
import { OrderStatusBadge } from "../../components/order/OrderStatusBadge";

export function AdminOrdersPage() {
  const [orders, setOrders] = useState<OrderSummary[]>([]);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    adminApi
      .listOrders({ status: status || undefined, search: search || undefined, page })
      .then((res) => {
        setOrders(res.items);
        setTotalPages(res.total_pages);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [page, status]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-2xl font-bold text-stone-900">Orders</h1>
        <div className="flex flex-wrap gap-2">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setPage(1);
              load();
            }}
            className="flex gap-2"
          >
            <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Order #..." className="input-field w-44" />
            <button type="submit" className="btn-secondary">Find</button>
          </form>
          <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }} className="input-field w-auto">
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
      </div>

      {loading ? (
        <Spinner />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
              <tr>
                <th className="px-4 py-3">Order #</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Payment</th>
                <th className="px-4 py-3">Items</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3 text-right">Total</th>
                <th className="px-4 py-3 text-right">Manage</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100">
              {orders.map((order) => (
                <tr key={order.id} className="hover:bg-sand-50/70">
                  <td className="px-4 py-3 font-mono text-xs font-bold">{order.order_number}</td>
                  <td className="px-4 py-3"><OrderStatusBadge status={order.status} /></td>
                  <td className="px-4 py-3 text-xs capitalize text-stone-600">{order.payment_status || "—"}</td>
                  <td className="px-4 py-3">{order.item_count}</td>
                  <td className="px-4 py-3 text-xs text-stone-500">{formatDate(order.created_at)}</td>
                  <td className="px-4 py-3 text-right font-semibold">{formatMoney(order.total_cents)}</td>
                  <td className="px-4 py-3 text-right">
                    <Link to={`/admin/orders/${order.id}`} className="text-xs font-semibold text-forest-800 hover:underline">
                      Open →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="p-4">
            <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
          </div>
        </div>
      )}
    </div>
  );
}
