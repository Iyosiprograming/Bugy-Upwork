import { ORDER_STATUS_LABELS, orderStatusStyle } from "../../lib/format";

export function OrderStatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${orderStatusStyle(status)}`}
    >
      {ORDER_STATUS_LABELS[status] || status}
    </span>
  );
}
