import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, Check, Minus, Plus, ShieldCheck, ShoppingBag, Truck } from "lucide-react";
import { catalogApi } from "../api/catalog";
import type { ProductDetail } from "../types";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { formatMoney } from "../lib/format";
import { Alert, Spinner } from "../components/ui";
import { ProductCard } from "../components/product/ProductCard";

export function ProductDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const { addItem, setDrawerOpen } = useCart();
  const { notify } = useToast();

  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [selectedVariantId, setSelectedVariantId] = useState<string | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!slug) return;
    let active = true;
    setLoading(true);
    setError(null);
    catalogApi
      .getProduct(slug)
      .then((data) => {
        if (!active) return;
        setProduct(data);
        const firstInStock = data.variants.find((v) => v.stock_quantity > 0) || data.variants[0];
        setSelectedVariantId((prev) => prev ?? (firstInStock?.id ?? null));
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Product not found.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [slug]);

  if (loading) return <Spinner label="Loading product details..." />;
  if (error || !product) {
    return (
      <div className="container-page py-16">
        <Alert variant="error" title="Product unavailable">
          {error || "We could not find this product."}
        </Alert>
        <Link to="/products" className="btn-secondary mt-5">
          <ArrowLeft className="h-4 w-4" />
          Back to Catalog
        </Link>
      </div>
    );
  }

  const selectedVariant =
    product.variants.find((v) => v.id === selectedVariantId) || product.variants[0] || null;
  const activeImage =
    selectedVariant?.image_url ||
    product.images.find((i) => i.is_primary)?.url ||
    product.images[0]?.url ||
    "/images/hero-kestrel.svg";
  const inStock = (selectedVariant?.stock_quantity ?? 0) > 0;

  const handleAdd = async () => {
    const targetVariantId = selectedVariantId || selectedVariant?.id;
    if (!targetVariantId || !inStock) return;
    setAdding(true);
    try {
      await addItem(targetVariantId, quantity);
      notify(`Added ${quantity} × ${product.name} (${selectedVariant?.title || ""}) to cart.`, "success");
      setDrawerOpen(true);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Could not add to cart.", "error");
    } finally {
      setAdding(false);
    }
  };

  return (
    <div className="container-page py-10">
      <nav aria-label="Breadcrumb" className="mb-6 flex items-center gap-2 text-xs text-stone-500">
        <Link to="/" className="hover:text-stone-900">Home</Link>
        <span>/</span>
        <Link to={`/products?category=${product.category_slug}`} className="hover:text-stone-900">
          {product.category_name}
        </Link>
        <span>/</span>
        <span className="text-stone-900">{product.name}</span>
      </nav>

      <div className="grid gap-10 lg:grid-cols-2">
        <div className="overflow-hidden rounded-3xl border border-stone-200 bg-sand-100">
          <img
            src={activeImage}
            alt={`${product.name}${selectedVariant ? ` - ${selectedVariant.title}` : ""}`}
            className="aspect-square w-full object-cover"
          />
        </div>

        <div className="flex flex-col">
          <p className="text-xs font-bold uppercase tracking-wider text-terracotta-500">
            {product.category_name} · {product.brand}
          </p>
          <h1 className="mt-2 font-display text-3xl font-bold text-stone-900 sm:text-4xl">
            {product.name}
          </h1>

          <div className="mt-4 flex items-baseline gap-3">
            <span className="text-2xl font-bold text-stone-900" data-testid="product-price">
              {formatMoney(selectedVariant?.price_cents ?? product.base_price_cents)}
            </span>
            {product.compare_at_price_cents &&
              product.compare_at_price_cents > (selectedVariant?.price_cents ?? product.base_price_cents) && (
                <span className="text-base text-stone-400 line-through">
                  {formatMoney(product.compare_at_price_cents)}
                </span>
              )}
          </div>

          <p className="mt-4 text-sm leading-relaxed text-stone-600">{product.description}</p>

          {/* Variant selector */}
          {product.variants.length > 0 && (
            <div className="mt-7">
              <div className="flex items-center justify-between">
                <p className="label-text mb-0">Option</p>
                {selectedVariant && (
                  <span className="text-xs font-mono text-stone-500">SKU: {selectedVariant.sku}</span>
                )}
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2.5">
                {product.variants.map((variant) => {
                  const selected = variant.id === selectedVariant?.id;
                  return (
                    <button
                      key={variant.id}
                      type="button"
                      onClick={() => {
                        setSelectedVariantId(variant.id);
                        setQuantity(1);
                      }}
                      className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-sm font-medium transition ${
                        selected
                          ? "border-forest-800 bg-forest-800/5 text-forest-900 ring-1 ring-forest-800"
                          : "border-stone-300 bg-white text-stone-700 hover:border-stone-400"
                      } ${variant.stock_quantity === 0 ? "opacity-60" : ""}`}
                    >
                      {variant.color_hex && (
                        <span
                          className="h-3.5 w-3.5 rounded-full border border-stone-300"
                          style={{ backgroundColor: variant.color_hex }}
                        />
                      )}
                      <span>{variant.title}</span>
                      {variant.stock_quantity === 0 && (
                        <span className="text-[11px] text-stone-500">(Out)</span>
                      )}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Stock badge */}
          <div className="mt-5">
            {!inStock ? (
              <span className="inline-flex items-center rounded-full bg-stone-200 px-3 py-1 text-xs font-semibold text-stone-700">
                Currently out of stock
              </span>
            ) : (selectedVariant?.stock_quantity ?? 0) <= (selectedVariant?.low_stock_threshold ?? 5) ? (
              <span className="inline-flex items-center rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-900">
                Low stock — only {selectedVariant?.stock_quantity} left
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800">
                <Check className="h-3.5 w-3.5" />
                In stock ({selectedVariant?.stock_quantity} available)
              </span>
            )}
          </div>

          {/* Quantity + Add */}
          <div className="mt-6 flex flex-wrap items-center gap-3">
            <div className="inline-flex items-center rounded-xl border border-stone-300 bg-white">
              <button
                type="button"
                onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                disabled={quantity <= 1}
                className="px-3.5 py-2.5 text-stone-600 hover:bg-sand-100 disabled:opacity-40"
                aria-label="Decrease quantity"
              >
                <Minus className="h-4 w-4" />
              </button>
              <span className="min-w-[2.5rem] text-center text-sm font-semibold">{quantity}</span>
              <button
                type="button"
                onClick={() =>
                  setQuantity((q) => Math.min(selectedVariant?.stock_quantity ?? 1, q + 1))
                }
                disabled={!inStock || quantity >= (selectedVariant?.stock_quantity ?? 1)}
                className="px-3.5 py-2.5 text-stone-600 hover:bg-sand-100 disabled:opacity-40"
                aria-label="Increase quantity"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>

            <button
              type="button"
              onClick={handleAdd}
              disabled={!inStock || adding}
              className="btn-primary flex-1 py-3"
              data-testid="add-to-cart-button"
            >
              <ShoppingBag className="h-4 w-4" />
              {adding ? "Adding..." : inStock ? "Add to Cart" : "Out of Stock"}
            </button>
          </div>

          {/* Specs */}
          <div className="mt-8 grid grid-cols-1 gap-3 rounded-2xl border border-stone-200 bg-white p-5 text-sm sm:grid-cols-3">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-stone-500">Material</p>
              <p className="mt-1 font-medium text-stone-900">{product.material || "—"}</p>
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-stone-500">Dimensions</p>
              <p className="mt-1 font-medium text-stone-900">{product.dimensions || "—"}</p>
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-stone-500">Weight</p>
              <p className="mt-1 font-medium text-stone-900">
                {product.weight_grams ? `${product.weight_grams} g` : "—"}
              </p>
            </div>
          </div>

          <div className="mt-5 flex flex-wrap gap-6 text-xs text-stone-600">
            <span className="inline-flex items-center gap-1.5">
              <Truck className="h-4 w-4 text-forest-700" />
              Free standard shipping over $75
            </span>
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="h-4 w-4 text-forest-700" />
              5-year repair warranty
            </span>
          </div>
        </div>
      </div>

      {/* Related products */}
      {product.related_products.length > 0 && (
        <section className="mt-20 border-t border-stone-200 pt-12">
          <h2 className="font-display text-2xl font-bold text-stone-900">Related Gear</h2>
          <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {product.related_products.map((rel) => (
              <ProductCard key={rel.id} product={rel} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
