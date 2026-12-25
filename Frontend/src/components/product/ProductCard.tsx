import { Link } from "react-router-dom";
import { ShoppingBag } from "lucide-react";
import type { ProductCard as ProductCardType } from "../../types";
import { formatMoney } from "../../lib/format";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";

export function ProductCard({ product }: { product: ProductCardType }) {
  const { addItem, setDrawerOpen } = useCart();
  const { notify } = useToast();

  const onSale =
    product.compare_at_price_cents && product.compare_at_price_cents > product.min_price_cents;

  const handleQuickAdd = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!product.default_variant_id || !product.in_stock) return;
    try {
      await addItem(product.default_variant_id, 1);
      notify(`Added ${product.name} to cart.`, "success");
      setDrawerOpen(true);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not add item.", "error");
    }
  };

  return (
    <Link
      to={`/products/${product.slug}`}
      className="group card-surface flex h-full flex-col overflow-hidden transition hover:-translate-y-0.5 hover:shadow-md"
    >
      <div className="relative aspect-square overflow-hidden bg-sand-100">
        {product.primary_image_url ? (
          <img
            src={product.primary_image_url}
            alt={product.name}
            loading="lazy"
            className="h-full w-full object-cover transition duration-300 group-hover:scale-[1.03]"
          />
        ) : (
          <div className="flex h-full items-center justify-center text-stone-400">No image</div>
        )}
        <div className="absolute left-3 top-3 flex flex-col gap-1.5">
          {!product.in_stock && (
            <span className="rounded-full bg-stone-900/85 px-2.5 py-0.5 text-[11px] font-semibold text-white">
              Sold Out
            </span>
          )}
          {product.in_stock && product.total_stock <= 3 && (
            <span className="rounded-full bg-amber-100/95 px-2.5 py-0.5 text-[11px] font-semibold text-amber-900">
              Only {product.total_stock} left
            </span>
          )}
          {onSale && (
            <span className="rounded-full bg-terracotta-500 px-2.5 py-0.5 text-[11px] font-semibold text-white">
              Sale
            </span>
          )}
        </div>
        {product.in_stock && product.default_variant_id && (
          <button
            type="button"
            onClick={handleQuickAdd}
            className="absolute bottom-3 right-3 inline-flex items-center gap-1.5 rounded-full bg-white/95 px-3 py-1.5 text-xs font-semibold text-forest-800 shadow-sm opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition hover:bg-forest-800 hover:text-white"
            aria-label={`Quick add ${product.name}`}
          >
            <ShoppingBag className="h-3.5 w-3.5" />
            Add
          </button>
        )}
      </div>

      <div className="flex flex-1 flex-col p-4">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-stone-500">
          {product.category_name}
        </p>
        <h3 className="mt-1 font-display text-sm font-semibold leading-snug text-stone-900 group-hover:text-forest-700">
          {product.name}
        </h3>
        <p className="mt-1 line-clamp-2 text-xs text-stone-500">{product.short_description}</p>

        <div className="mt-auto flex items-center justify-between pt-3">
          <div className="flex items-baseline gap-2">
            <span className="text-sm font-bold text-stone-900">
              {product.min_price_cents === product.max_price_cents
                ? formatMoney(product.min_price_cents)
                : `${formatMoney(product.min_price_cents)}+`}
            </span>
            {onSale && product.compare_at_price_cents && (
              <span className="text-xs text-stone-400 line-through">
                {formatMoney(product.compare_at_price_cents)}
              </span>
            )}
          </div>
          {product.variant_count > 1 && (
            <span className="text-[11px] font-medium text-stone-500">
              {product.variant_count} options
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}
