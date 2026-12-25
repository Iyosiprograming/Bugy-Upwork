import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { adminApi } from "../../api/admin";
import type { Category, ProductCard } from "../../types";
import { formatMoney, slugify } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Pagination, Spinner } from "../../components/ui";

export function AdminProductsPage() {
  const { notify } = useToast();
  const [products, setProducts] = useState<ProductCard[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  const [newProd, setNewProd] = useState({
    name: "",
    slug: "",
    category_id: "",
    short_description: "",
    base_price_dollars: "49.00",
    sku: "",
    variant_title: "Obsidian",
    stock_quantity: "25",
    is_featured: false,
  });

  const load = () => {
    setLoading(true);
    Promise.all([
      adminApi.listProducts({ search: search || undefined, page, page_size: 15 }),
      adminApi.listCategories(),
    ])
      .then(([prodPage, cats]) => {
        setProducts(prodPage.items);
        setTotalPages(prodPage.total_pages);
        setCategories(cats);
        if (!newProd.category_id && cats.length > 0) {
          setNewProd((prev) => ({ ...prev, category_id: cats[0].id }));
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [page]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const priceCents = Math.round(Number(newProd.base_price_dollars) * 100);
    try {
      await adminApi.createProduct({
        category_id: newProd.category_id,
        name: newProd.name.trim(),
        slug: newProd.slug.trim() || slugify(newProd.name),
        short_description: newProd.short_description.trim(),
        description: newProd.short_description.trim(),
        base_price_cents: priceCents,
        is_featured: newProd.is_featured,
        is_active: true,
        variants: [
          {
            sku: newProd.sku.trim().toUpperCase(),
            title: newProd.variant_title.trim(),
            price_cents: priceCents,
            stock_quantity: Number(newProd.stock_quantity),
          },
        ],
      });
      notify("Product created.", "success");
      setShowCreate(false);
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Create failed.", "error");
    }
  };

  const toggleActive = async (prod: ProductCard) => {
    try {
      await adminApi.updateProduct(prod.id, { is_active: !prod.is_active });
      notify(`${prod.name} ${prod.is_active ? "archived" : "activated"}.`, "info");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Update failed.", "error");
    }
  };

  const quickPriceUpdate = async (prod: ProductCard) => {
    const raw = window.prompt(
      `New base price (USD) for ${prod.name}:`,
      (prod.base_price_cents / 100).toFixed(2),
    );
    if (!raw) return;
    const cents = Math.round(Number(raw) * 100);
    if (Number.isNaN(cents) || cents < 0) return;
    try {
      await adminApi.updateProduct(prod.id, { base_price_cents: cents });
      if (prod.default_variant_id) {
        await adminApi.updateVariant(prod.default_variant_id, { price_cents: cents });
      }
      notify("Price updated.", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Price update failed.", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-stone-900">Products</h1>
          <p className="text-sm text-stone-500">Manage catalog items, pricing, and visibility.</p>
        </div>
        <button type="button" onClick={() => setShowCreate((v) => !v)} className="btn-primary">
          <Plus className="h-4 w-4" />
          New Product
        </button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="card-surface grid gap-4 p-6 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label className="label-text">Name</label>
            <input
              required
              value={newProd.name}
              onChange={(e) => setNewProd({ ...newProd, name: e.target.value, slug: slugify(e.target.value) })}
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text">Slug</label>
            <input required value={newProd.slug} onChange={(e) => setNewProd({ ...newProd, slug: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Category</label>
            <select value={newProd.category_id} onChange={(e) => setNewProd({ ...newProd, category_id: e.target.value })} className="input-field">
              {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Base Price (USD)</label>
            <input type="number" step="0.01" min="0" required value={newProd.base_price_dollars} onChange={(e) => setNewProd({ ...newProd, base_price_dollars: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Initial Variant SKU</label>
            <input required value={newProd.sku} onChange={(e) => setNewProd({ ...newProd, sku: e.target.value })} placeholder="KST-NEW-001" className="input-field uppercase" />
          </div>
          <div>
            <label className="label-text">Initial Stock</label>
            <input type="number" min="0" required value={newProd.stock_quantity} onChange={(e) => setNewProd({ ...newProd, stock_quantity: e.target.value })} className="input-field" />
          </div>
          <div className="sm:col-span-2 lg:col-span-3">
            <label className="label-text">Short Description</label>
            <input required value={newProd.short_description} onChange={(e) => setNewProd({ ...newProd, short_description: e.target.value })} className="input-field" />
          </div>
          <div className="flex items-center gap-4 sm:col-span-2 lg:col-span-3">
            <button type="submit" className="btn-primary">Create Product</button>
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
          </div>
        </form>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          setPage(1);
          load();
        }}
        className="flex max-w-sm gap-2"
      >
        <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search products..." className="input-field" />
        <button type="submit" className="btn-secondary">Search</button>
      </form>

      {loading ? (
        <Spinner />
      ) : (
        <div className="card-surface overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
                <tr>
                  <th className="px-4 py-3">Product</th>
                  <th className="px-4 py-3">Category</th>
                  <th className="px-4 py-3">Price</th>
                  <th className="px-4 py-3">Stock</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100">
                {products.map((prod) => (
                  <tr key={prod.id} className="hover:bg-sand-50/70">
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-3">
                        <img src={prod.primary_image_url || "/images/hero-kestrel.svg"} alt={prod.name} className="h-10 w-10 rounded-lg border border-stone-200 object-cover" />
                        <div>
                          <p className="font-semibold text-stone-900">{prod.name}</p>
                          <p className="text-xs text-stone-500">{prod.variant_count} variants</p>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-stone-600">{prod.category_name}</td>
                    <td className="px-4 py-3 font-semibold">{formatMoney(prod.min_price_cents)}</td>
                    <td className="px-4 py-3">{prod.total_stock}</td>
                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${prod.is_active ? "bg-emerald-50 text-emerald-800" : "bg-stone-200 text-stone-700"}`}>
                        {prod.is_active ? "Active" : "Archived"}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right space-x-3 text-xs font-semibold">
                      <button type="button" onClick={() => quickPriceUpdate(prod)} className="text-forest-800 hover:underline">
                        Edit Price
                      </button>
                      <button type="button" onClick={() => toggleActive(prod)} className="text-stone-600 hover:underline">
                        {prod.is_active ? "Archive" : "Activate"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="p-4">
            <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
          </div>
        </div>
      )}
    </div>
  );
}
