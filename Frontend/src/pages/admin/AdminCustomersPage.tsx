import { useEffect, useState } from "react";
import { adminApi } from "../../api/admin";
import type { AdminCustomer } from "../../types";
import { formatDate, formatMoney } from "../../lib/format";
import { Spinner } from "../../components/ui";

export function AdminCustomersPage() {
  const [customers, setCustomers] = useState<AdminCustomer[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminApi
      .listCustomers()
      .then(setCustomers)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <h1 className="font-display text-2xl font-bold text-stone-900">Customers & Accounts</h1>
      <div className="card-surface overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3">Orders</th>
              <th className="px-4 py-3">Lifetime Spent</th>
              <th className="px-4 py-3">Joined</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100">
            {customers.map((c) => (
              <tr key={c.id}>
                <td className="px-4 py-3 font-semibold text-stone-900">{c.full_name}</td>
                <td className="px-4 py-3 text-stone-600">{c.email}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${c.role === "admin" ? "bg-forest-800/10 text-forest-800" : "bg-stone-100 text-stone-700"}`}>
                    {c.role}
                  </span>
                </td>
                <td className="px-4 py-3">{c.orders_count}</td>
                <td className="px-4 py-3 font-semibold">{formatMoney(c.lifetime_spent_cents)}</td>
                <td className="px-4 py-3 text-xs text-stone-500">{formatDate(c.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
