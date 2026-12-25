import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { adminApi } from "../../api/admin";
import type { Category } from "../../types";
import { slugify } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { Spinner } from "../../components/ui";

export function AdminCategoriesPage() {
  const { notify } = useToast();
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ name: "", slug: "", description: "", sort_order: 10 });

  const load = () => {
    setLoading(true);
    adminApi
      .listCategories()
      .then(setCategories)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await adminApi.createCategory({
        ...form,
        slug: form.slug || slugify(form.name),
      });
      setForm({ name: "", slug: "", description: "", sort_order: 10 });
      setShowCreate(false);
      notify("Category created.", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not create category.", "error");
    }
  };

  const toggleActive = async (cat: Category) => {
    try {
      await adminApi.updateCategory(cat.id, { is_active: !cat.is_active });
      notify("Category updated.", "info");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Update failed.", "error");
    }
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold text-stone-900">Categories</h1>
        <button type="button" onClick={() => setShowCreate((v) => !v)} className="btn-primary">
          <Plus className="h-4 w-4" />
          New Category
        </button>
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="card-surface grid gap-4 p-5 sm:grid-cols-2">
          <div>
            <label className="label-text">Name</label>
            <input
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value, slug: slugify(e.target.value) })}
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text">Slug</label>
            <input required value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} className="input-field" />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Description</label>
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" />
          </div>
          <div className="flex gap-2 sm:col-span-2">
            <button type="submit" className="btn-primary">Create</button>
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
          </div>
        </form>
      )}

      <div className="card-surface overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-sand-50 text-xs uppercase tracking-wide text-stone-500">
            <tr>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Slug</th>
              <th className="px-4 py-3">Products</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100">
            {categories.map((cat) => (
              <tr key={cat.id}>
                <td className="px-4 py-3 font-semibold text-stone-900">{cat.name}</td>
                <td className="px-4 py-3 font-mono text-xs text-stone-600">{cat.slug}</td>
                <td className="px-4 py-3">{cat.product_count}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${cat.is_active ? "bg-emerald-50 text-emerald-800" : "bg-stone-200 text-stone-700"}`}>
                    {cat.is_active ? "Active" : "Hidden"}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <button type="button" onClick={() => toggleActive(cat)} className="text-xs font-semibold text-forest-800 hover:underline">
                    {cat.is_active ? "Hide" : "Show"}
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
