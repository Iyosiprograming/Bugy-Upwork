import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi } from "../../api/admin";
import type { ReturnRequest } from "../../types";
import { formatDate, formatMoney } from "../../lib/format";
import { useToast } from "../../context/ToastContext";
import { EmptyState, Spinner } from "../../components/ui";

export function AdminReturnsPage() {
  const { notify } = useToast();
  const [returns, setReturns] = useState<ReturnRequest[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    adminApi
      .listReturns()
      .then(setReturns)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const resolve = async (id: string, status: "approved" | "rejected" | "completed") => {
    const admin_note = window.prompt(`Optional admin note for marking as ${status}:`) || undefined;
    try {
      await adminApi.resolveReturn(id, { status, admin_note });
      notify(`Request marked as ${status}.`, "success");
      load();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Resolution failed.", "error");
    }
  };

  if (loading) return <Spinner />;

  return (
    <div className="space-y-6">
      <h1 className="font-display text-2xl font-bold text-stone-900">Cancellation & Return Requests</h1>

      {returns.length === 0 ? (
        <EmptyState title="No return requests" description="Customer return and cancellation requests will appear here." />
      ) : (
        <div className="space-y-3">
          {returns.map((req) => (
            <div key={req.id} className="card-surface flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
              <div className="space-y-1 text-sm">
                <div className="flex flex-wrap items-center gap-2">
                  <Link to={`/admin/orders/${req.order_id}`} className="font-mono text-xs font-bold text-forest-800 hover:underline">
                    Order {req.order_id.slice(0, 8)}...
                  </Link>
                  <span className="rounded-full bg-sand-100 px-2.5 py-0.5 text-xs font-semibold capitalize">
                    {req.request_type}
                  </span>
                  <span className="rounded-full border border-stone-200 px-2.5 py-0.5 text-xs font-semibold capitalize">
                    {req.status}
                  </span>
                </div>
                <p className="text-stone-700">{req.reason}</p>
                <p className="text-xs text-stone-500">
                  Requested {formatDate(req.created_at)} · Refund amount: {formatMoney(req.refund_amount_cents)}
                </p>
                {req.admin_note && <p className="text-xs font-medium text-forest-800">Note: {req.admin_note}</p>}
              </div>

              {(req.status === "requested" || req.status === "approved") && (
                <div className="flex shrink-0 flex-wrap gap-2">
                  {req.status === "requested" && (
                    <button type="button" onClick={() => resolve(req.id, "approved")} className="btn-secondary text-xs">
                      Approve
                    </button>
                  )}
                  <button type="button" onClick={() => resolve(req.id, "completed")} className="btn-primary text-xs">
                    Complete & Refund
                  </button>
                  {req.status === "requested" && (
                    <button type="button" onClick={() => resolve(req.id, "rejected")} className="btn-danger text-xs">
                      Reject
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
