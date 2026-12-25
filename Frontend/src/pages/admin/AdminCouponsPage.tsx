import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { adminApi } from "../../api/admin";
import type { Coupon } from "../../types";
import { formatDate, formatMoney } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Spinner } from "../../components/ui";

export function AdminCouponsPage() {
  const { notify } = useToast();
  const [coupons, setCoupons] = useState<Coupon[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({
    code: "",
    description: "",
    discount_type: "percentage",
    discount_value: "15",
    min_order_dollars: "50",
    max_uses: "100",
    max_uses_per_user: "1",
  });

  const load = () => {
    setLoading(true);
    adminApi
      .listCoupons()
      .then(setCoupons)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await adminApi.createCoupon({
        code: form.code.trim().toUpperCase(),
        description: form.description,
        discount_type: form.discount_type,
        discount_value:
          form.discount_type === "fixed_amount"
            ? Math.round(Number(form.discount_value) * 100)
            : form.discount_type === "free_shipping"
              ? 0
              : Number(form.discount_value),
        min_order_cents: Math.round(Number(form.min_order_dollars) * 100),
        max_uses: form.max_uses ? Number(form.max_uses) : null,
        max_uses_per_user: Number(form.max_uses_per_user) || 1,
        is_active: true,
      });
      notify("Coupon created.", "success");
      setShowCreate(false);
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not create coupon.", "error");
    }
  };

  const toggleActive = async (c: Coupon) => {
    try {
      await adminApi.updateCoupon(c.id, { is_active: !c.is_active });
      notify(`Coupon ${c.code} updated.`, "info");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Update failed.", "error");
    }
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold text-stone-900">Coupons & Promotions</h1>
        <button type="button" onClick={() => setShowCreate((v) => !v)} className="btn-primary">
          <Plus className="h-4 w-4" />
          New Coupon
        </button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="card-surface grid gap-4 p-5 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label className="label-text">Code</label>
            <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="input-field uppercase" />
          </div>
          <div>
            <label className="label-text">Type</label>
            <select value={form.discount_type} onChange={(e) => setForm({ ...form, discount_type: e.target.value })} className="input-field">
              <option value="percentage">Percentage (%)</option>
              <option value="fixed_amount">Fixed Amount ($)</option>
              <option value="free_shipping">Free Shipping</option>
            </select>
          </div>
          <div>
            <label className="label-text">Value (% or $)</label>
            <input type="number" step="0.01" min="0" value={form.discount_value} onChange={(e) => setForm({ ...form, discount_value: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Min Order ($)</label>
            <input type="number" min="0" value={form.min_order_dollars} onChange={(e) => setForm({ ...form, min_order_dollars: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Max Total Uses</label>
            <input type="number" min="1" value={form.max_uses} onChange={(e) => setForm({ ...form, max_uses: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Per-User Limit</label>
            <input type="number" min="1" value={form.max_uses_per_user} onChange={(e) => setForm({ ...form, max_uses_per_user: e.target.value })} className="input-field" />
          </div>
          <div className="sm:col-span-2 lg:col-span-3">
            <label className="label-text">Description</label>
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" />
          </div>
          <div className="flex gap-2 sm:col-span-2 lg:col-span-3">
            <button type="submit" className="btn-primary">Create Coupon</button>
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
          </div>
        </form>
      )}

      <div className="card-surface overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th className="px-4 py-3">Code</th>
              <th className="px-4 py-3">Discount</th>
              <th className="px-4 py-3">Min Order</th>
              <th className="px-4 py-3">Usage</th>
              <th className="px-4 py-3">Expires</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100">
            {coupons.map((c) => (
              <tr key={c.id}>
                <td className="px-4 py-3 font-mono font-bold text-stone-900">{c.code}</td>
                <td className="px-4 py-3">
                  {c.discount_type === "percentage"
                    ? `${c.discount_value}%`
                    : c.discount_type === "fixed_amount"
                      ? formatMoney(c.discount_value)
                      : "Free Shipping"}
                </td>
                <td className="px-4 py-3">{formatMoney(c.min_order_cents)}</td>
                <td className="px-4 py-3">{c.times_used} / {c.max_uses ?? "∞"}</td>
                <td className="px-4 py-3 text-xs text-stone-500">{formatDate(c.expires_at)}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${c.is_active ? "bg-emerald-50 text-emerald-800" : "bg-stone-200 text-stone-700"}`}>
                    {c.is_active ? "Active" : "Disabled"}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <button type="button" onClick={() => toggleActive(c)} className="text-xs font-semibold text-forest-800 hover:underline">
                    {c.is_active ? "Disable" : "Enable"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
