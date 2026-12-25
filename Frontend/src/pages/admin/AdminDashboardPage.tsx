import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, DollarSign, Package, RotateCcw, ShoppingCart, Users } from "lucide-react";
import { adminApi } from "../../api/admin";
import type { DashboardStats } from "../../types";
import { formatDate, formatMoney, ORDER_STATUS_LABELS } from "../../lib/format";
import { Alert, Spinner } from "../../components/ui";
import { OrderStatusBadge } from "../../components/order/OrderStatusBadge";

export function AdminDashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    adminApi
      .getStats()
      .then(setStats)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load stats."));
  }, []);

  if (error) return <Alert variant="error">{error}</Alert>;
  if (!stats) return <Spinner label="Loading analytics..." />;

  const kpis = [
    { label: "Revenue (Paid+)", value: formatMoney(stats.total_revenue_cents), icon: DollarSign, sub: `${stats.paid_orders_count} revenue orders` },
    { label: "Avg Order Value", value: formatMoney(stats.average_order_value_cents), icon: ShoppingCart, sub: `${stats.total_orders_count} total orders` },
    { label: "Customers", value: String(stats.total_customers), icon: Users, sub: "Registered shoppers" },
    { label: "Active Products", value: String(stats.active_products_count), icon: Package, sub: `${stats.pending_orders_count} pending orders` },
    { label: "Low / Out of Stock", value: `${stats.low_stock_variants_count} / ${stats.out_of_stock_variants_count}`, icon: AlertTriangle, sub: "Variants needing restock" },
    { label: "Open Returns", value: String(stats.open_return_requests_count), icon: RotateCcw, sub: "Awaiting review" },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-stone-900">Dashboard Overview</h1>
        <p className="text-sm text-stone-500">Live operational snapshot from the store database.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {kpis.map((kpi) => (
          <div key={kpi.label} className="card-surface p-5">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold uppercase tracking-wide text-stone-500">{kpi.label}</p>
              <kpi.icon className="h-4 w-4 text-forest-700" />
            </div>
            <p className="mt-2 font-display text-2xl font-extrabold text-stone-900">{kpi.value}</p>
            <p className="mt-1 text-xs text-stone-500">{kpi.sub}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_340px]">
        <section className="card-surface overflow-hidden">
          <div className="flex items-center justify-between border-b border-stone-200 px-5 py-4">
            <h2 className="font-display text-base font-bold text-stone-900">Recent Orders</h2>
            <Link to="/admin/orders" className="text-xs font-semibold text-forest-800 hover:underline">
              Manage all →
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
                <tr>
                  <th className="px-5 py-3">Order</th>
                  <th className="px-5 py-3">Customer</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Date</th>
                  <th className="px-5 py-3 text-right">Total</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100">
                {stats.recent_orders.map((order) => (
                  <tr key={order.id} className="hover:bg-sand-50/70">
                    <td className="px-5 py-3 font-mono text-xs font-semibold">
                      <Link to={`/admin/orders/${order.id}`} className="text-forest-800 hover:underline">
                        {order.order_number}
                      </Link>
                    </td>
                    <td className="px-5 py-3 text-stone-700">{order.customer_name}</td>
                    <td className="px-5 py-3"><OrderStatusBadge status={order.status} /></td>
                    <td className="px-5 py-3 text-xs text-stone-500">{formatDate(order.created_at)}</td>
                    <td className="px-5 py-3 text-right font-semibold">{formatMoney(order.total_cents)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card-surface p-5">
          <h2 className="font-display text-base font-bold text-stone-900">Orders by Status</h2>
          <div className="mt-4 space-y-2.5 text-sm">
            {Object.entries(stats.orders_by_status).map(([st, count]) => (
              <div key={st} className="flex items-center justify-between">
                <span className="text-stone-600">{ORDER_STATUS_LABELS[st] || st}</span>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-stone-400">
                    {formatMoney(stats.revenue_by_status[st] || 0)}
                  </span>
                  <span className="min-w-[2rem] rounded-full bg-sand-100 px-2 py-0.5 text-center text-xs font-bold text-stone-900">
                    {count}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
