import { useEffect, useState } from "react";
import { MapPin, Plus, Trash2 } from "lucide-react";
import { authApi } from "../../api/auth";
import { useToast } from "../../context/ToastContext";
import type { Address } from "../../types";
import { EmptyState, Spinner } from "../../components/ui";

const initialForm = {
  label: "Home",
  recipient_name: "",
  line1: "",
  line2: "",
  city: "",
  state: "",
  postal_code: "",
  country: "US",
  phone: "",
  is_default: false,
};

export function AccountAddressesPage() {
  const { notify } = useToast();
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(initialForm);
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    authApi
      .listAddresses()
      .then(setAddresses)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await authApi.createAddress({
        ...form,
        line2: form.line2 || null,
        phone: form.phone || null,
      });
      setForm(initialForm);
      setShowForm(false);
      notify("Address saved.", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not save address.", "error");
    } finally {
      setSaving(false);
    }
  };

  const handleSetDefault = async (id: string) => {
    try {
      await authApi.updateAddress(id, { is_default: true });
      notify("Default address updated.", "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Update failed.", "error");
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await authApi.deleteAddress(id);
      notify("Address removed.", "info");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Delete failed.", "error");
    }
  };

  if (loading) return <Spinner label="Loading addresses..." />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold text-stone-900">Shipping Addresses</h1>
        <button type="button" onClick={() => setShowForm((v) => !v)} className="btn-primary">
          <Plus className="h-4 w-4" />
          Add Address
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="card-surface grid gap-4 p-6 sm:grid-cols-2">
          <div>
            <label className="label-text">Label</label>
            <input required value={form.label} onChange={(e) => setForm({ ...form, label: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Recipient Name</label>
            <input required value={form.recipient_name} onChange={(e) => setForm({ ...form, recipient_name: e.target.value })} className="input-field" />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Address Line 1</label>
            <input required value={form.line1} onChange={(e) => setForm({ ...form, line1: e.target.value })} className="input-field" />
          </div>
          <div className="sm:col-span-2">
            <label className="label-text">Address Line 2 (Optional)</label>
            <input value={form.line2} onChange={(e) => setForm({ ...form, line2: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">City</label>
            <input required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">State</label>
            <input required value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Postal Code</label>
            <input required value={form.postal_code} onChange={(e) => setForm({ ...form, postal_code: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Phone (Optional)</label>
            <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="input-field" />
          </div>
          <label className="flex items-center gap-2 text-sm text-stone-700 sm:col-span-2">
            <input
              type="checkbox"
              checked={form.is_default}
              onChange={(e) => setForm({ ...form, is_default: e.target.checked })}
              className="h-4 w-4 rounded border-stone-300"
            />
            Set as default shipping address
          </label>
          <div className="flex gap-2 sm:col-span-2">
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? "Saving..." : "Save Address"}
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
              Cancel
            </button>
          </div>
        </form>
      )}

      {addresses.length === 0 ? (
        <EmptyState
          icon={<MapPin className="h-8 w-8" />}
          title="No saved addresses"
          description="Save a shipping address to speed up future checkouts."
        />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {addresses.map((addr) => (
            <div key={addr.id} className="card-surface flex flex-col p-5 text-sm">
              <div className="flex items-center justify-between">
                <p className="font-bold text-stone-900">{addr.label}</p>
                {addr.is_default && (
                  <span className="rounded-full bg-forest-800/10 px-2.5 py-0.5 text-[11px] font-semibold text-forest-800">
                    Default
                  </span>
                )}
              </div>
              <p className="mt-2 text-stone-700">{addr.recipient_name}</p>
              <p className="text-stone-600">{addr.line1}{addr.line2 ? `, ${addr.line2}` : ""}</p>
              <p className="text-stone-600">{addr.city}, {addr.state} {addr.postal_code} ({addr.country})</p>
              <div className="mt-auto flex items-center justify-between pt-4">
                {!addr.is_default ? (
                  <button
                    type="button"
                    onClick={() => handleSetDefault(addr.id)}
                    className="text-xs font-semibold text-forest-800 hover:underline"
                  >
                    Set default
                  </button>
                ) : (
                  <span />
                )}
                <button
                  type="button"
                  onClick={() => handleDelete(addr.id)}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-red-600 hover:underline"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
