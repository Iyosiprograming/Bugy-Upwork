import { useEffect, useState } from "react";
import { adminApi } from "../../api/admin";
import type { InventoryItem, InventoryMovement } from "../../types";
import { formatDateTime } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Spinner } from "../../components/ui";

export function AdminInventoryPage() {
  const { notify } = useToast();
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [movements, setMovements] = useState<InventoryMovement[]>([]);
  const [lowStockOnly, setLowStockOnly] = useState(false);
  const [search, setSearch] = useState("");
  const [tab, setTab] = useState<"stock" | "movements">("stock");
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    Promise.all([
      adminApi.listInventory({ low_stock_only: lowStockOnly, search: search || undefined }),
      adminApi.listMovements(),
    ])
      .then(([inv, mov]) => {
        setItems(inv);
        setMovements(mov);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [lowStockOnly]);

  const adjust = async (item: InventoryItem, delta: number) => {
    try {
      await adminApi.adjustInventory(item.variant_id, {
        delta,
        reason: delta > 0 ? "restock_delivery" : "manual_adjustment",
        note: `Quick admin adjustment (${delta > 0 ? "+" : ""}${delta})`,
      });
      notify(`Updated ${item.sku} by ${delta > 0 ? "+" : ""}${delta}.`, "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Adjustment failed.", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-stone-900">Inventory & Movements</h1>
          <p className="text-sm text-stone-500">Track SKU stock levels and inspect the immutable ledger.</p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setTab("stock")}
            className={tab === "stock" ? "btn-primary" : "btn-secondary"}
          >
            Stock Levels
          </button>
          <button
            type="button"
            onClick={() => setTab("movements")}
            className={tab === "movements" ? "btn-primary" : "btn-secondary"}
          >
            Movement Ledger
          </button>
        </div>
      </div>

      {tab === "stock" && (
        <div className="flex flex-wrap items-center gap-4">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              load();
            }}
            className="flex gap-2"
          >
            <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search SKU or product..." className="input-field w-64" />
            <button type="submit" className="btn-secondary">Filter</button>
          </form>
          <label className="flex items-center gap-2 text-sm font-medium text-stone-700">
            <input
              type="checkbox"
              checked={lowStockOnly}
              onChange={(e) => setLowStockOnly(e.target.checked)}
              className="h-4 w-4 rounded border-stone-300"
            />
            Low / out of stock only
          </label>
        </div>
      )}

      {loading ? (
        <Spinner />
      ) : tab === "stock" ? (
        <div className="card-surface overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
              <tr>
                <th className="px-4 py-3">SKU</th>
                <th className="px-4 py-3">Product / Variant</th>
                <th className="px-4 py-3">Stock</th>
                <th className="px-4 py-3 text-right">Adjust</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100">
              {items.map((item) => (
                <tr key={item.variant_id}>
                  <td className="px-4 py-3 font-mono text-xs">{item.sku}</td>
                  <td className="px-4 py-3">
                    <p className="font-semibold text-stone-900">{item.product_name}</p>
                    <p className="text-xs text-stone-500">{item.variant_title} · {item.category_name}</p>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                      item.stock_quantity === 0
                        ? "bg-red-100 text-red-800"
                        : item.is_low_stock
                          ? "bg-amber-100 text-amber-900"
                          : "bg-emerald-50 text-emerald-800"
                    }`}>
                      {item.stock_quantity}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right space-x-2">
                    <button type="button" onClick={() => adjust(item, -1)} disabled={item.stock_quantity === 0} className="btn-secondary px-2.5 py-1 text-xs">-1</button>
                    <button type="button" onClick={() => adjust(item, 1)} className="btn-secondary px-2.5 py-1 text-xs">+1</button>
                    <button type="button" onClick={() => adjust(item, 10)} className="btn-secondary px-2.5 py-1 text-xs">+10</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">SKU</th>
                <th className="px-4 py-3">Reason</th>
                <th className="px-4 py-3">Delta</th>
                <th className="px-4 py-3">Before → After</th>
                <th className="px-4 py-3">Note</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100 text-xs">
              {movements.map((m) => (
                <tr key={m.id}>
                  <td className="px-4 py-3 text-stone-500">{formatDateTime(m.created_at)}</td>
                  <td className="px-4 py-3 font-mono">{m.sku}</td>
                  <td className="px-4 py-3 font-semibold">{m.reason}</td>
                  <td className={`px-4 py-3 font-bold ${m.delta >= 0 ? "text-emerald-700" : "text-red-700"}`}>
                    {m.delta >= 0 ? `+${m.delta}` : m.delta}
                  </td>
                  <td className="px-4 py-3">{m.quantity_before} → {m.quantity_after}</td>
                  <td className="px-4 py-3 text-stone-600">{m.note || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
