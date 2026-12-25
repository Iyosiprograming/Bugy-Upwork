import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { PackageSearch, SlidersHorizontal, X } from "lucide-react";
import { catalogApi } from "../api/catalog";
import type { Category, ProductCard as ProductCardType } from "../types";
import { ProductCard } from "../components/product/ProductCard";
import { Alert, EmptyState, Pagination, SkeletonCard } from "../components/ui";

export function ProductsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<ProductCardType[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  const search = searchParams.get("search") || "";
  const category = searchParams.get("category") || "";
  const minPrice = searchParams.get("min_price") || "";
  const maxPrice = searchParams.get("max_price") || "";
  const inStock = searchParams.get("in_stock") === "true";
  const featured = searchParams.get("featured") === "true";
  const sort = searchParams.get("sort") || "newest";
  const page = Math.max(1, Number(searchParams.get("page") || "1") || 1);

  const [searchInput, setSearchInput] = useState(search);
  const [minInput, setMinInput] = useState(minPrice);
  const [maxInput, setMaxInput] = useState(maxPrice);

  useEffect(() => {
    setSearchInput(search);
    setMinInput(minPrice);
    setMaxInput(maxPrice);
  }, [search, minPrice, maxPrice]);

  useEffect(() => {
    catalogApi.listCategories().then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    catalogApi
      .listProducts({
        search: search || undefined,
        category: category || undefined,
        min_price_cents: minPrice ? Math.round(Number(minPrice) * 100) : undefined,
        max_price_cents: maxPrice ? Math.round(Number(maxPrice) * 100) : undefined,
        in_stock: inStock ? true : undefined,
        featured: featured ? true : undefined,
        sort,
        page,
        page_size: 12,
      })
      .then((res) => {
        if (!active) return;
        setProducts(res.items);
        setTotal(res.total);
        setTotalPages(res.total_pages);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load products.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [search, category, minPrice, maxPrice, inStock, featured, sort, page]);

  const updateParams = (updates: Record<string, string | null>, resetPage = false) => {
    const next = new URLSearchParams(searchParams);
    Object.entries(updates).forEach(([k, v]) => {
      if (v === null || v === "") next.delete(k);
      else next.set(k, v);
    });
    if (resetPage) next.set("page", "1");
    setSearchParams(next);
  };

  const clearAll = () => {
    setSearchInput("");
    setMinInput("");
    setMaxInput("");
    setSearchParams(new URLSearchParams());
  };

  const handlePriceSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateParams({ min_price: minInput || null, max_price: maxInput || null });
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateParams({ search: searchInput.trim() || null });
  };

  const activeCategoryName = categories.find((c) => c.slug === category)?.name;

  const filtersContent = (
    <div className="space-y-6">
      <form onSubmit={handleSearchSubmit}>
        <label className="label-text" htmlFor="catalog-search">Search</label>
        <div className="flex gap-2">
          <input
            id="catalog-search"
            type="search"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Keyword..."
            className="input-field"
          />
          <button type="submit" className="btn-secondary shrink-0 px-3">Go</button>
        </div>
      </form>

      <div>
        <p className="label-text">Category</p>
        <ul className="space-y-1">
          <li>
            <button
              type="button"
              onClick={() => updateParams({ category: null })}
              className={`flex w-full items-center justify-between rounded-lg px-2.5 py-1.5 text-sm ${
                !category ? "bg-forest-800 font-semibold text-white" : "text-stone-700 hover:bg-sand-100"
              }`}
            >
              <span>All Products</span>
            </button>
          </li>
          {categories.map((cat) => (
            <li key={cat.id}>
              <button
                type="button"
                onClick={() => updateParams({ category: cat.slug })}
                className={`flex w-full items-center justify-between rounded-lg px-2.5 py-1.5 text-sm ${
                  category === cat.slug
                    ? "bg-forest-800 font-semibold text-white"
                    : "text-stone-700 hover:bg-sand-100"
                }`}
              >
                <span>{cat.name}</span>
                <span className="text-xs opacity-70">{cat.product_count}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>

      <form onSubmit={handlePriceSubmit}>
        <p className="label-text">Price Range (USD)</p>
        <div className="grid grid-cols-2 gap-2">
          <input
            type="number"
            min="0"
            placeholder="Min $"
            value={minInput}
            onChange={(e) => setMinInput(e.target.value)}
            className="input-field"
            aria-label="Minimum price"
          />
          <input
            type="number"
            min="0"
            placeholder="Max $"
            value={maxInput}
            onChange={(e) => setMaxInput(e.target.value)}
            className="input-field"
            aria-label="Maximum price"
          />
        </div>
        <button type="submit" className="btn-secondary mt-2 w-full">Apply Price</button>
      </form>

      <div className="space-y-2.5">
        <p className="label-text">Availability</p>
        <label className="flex cursor-pointer items-center gap-2 text-sm text-stone-700">
          <input
            type="checkbox"
            checked={inStock}
            onChange={(e) => updateParams({ in_stock: e.target.checked ? "true" : null })}
            className="h-4 w-4 rounded border-stone-300 text-forest-800 focus:ring-forest-700"
          />
          In stock only
        </label>
        <label className="flex cursor-pointer items-center gap-2 text-sm text-stone-700">
          <input
            type="checkbox"
            checked={featured}
            onChange={(e) => updateParams({ featured: e.target.checked ? "true" : null })}
            className="h-4 w-4 rounded border-stone-300 text-forest-800 focus:ring-forest-700"
          />
          Featured only
        </label>
      </div>

      {(search || category || minPrice || maxPrice || inStock || featured) && (
        <button
          type="button"
          onClick={clearAll}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-terracotta-600 hover:underline"
        >
          <X className="h-3.5 w-3.5" />
          Clear all filters
        </button>
      )}
    </div>
  );

  return (
    <div className="container-page py-10">
      <div className="flex flex-col gap-4 border-b border-stone-200 pb-6 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="font-display text-3xl font-bold text-stone-900">
            {activeCategoryName || (featured ? "Featured Gear" : "All Products")}
          </h1>
          <p className="mt-1 text-sm text-stone-500">
            Showing {products.length} of {total} product{total === 1 ? "" : "s"}
            {search ? ` matching "${search}"` : ""}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileFiltersOpen((v) => !v)}
            className="btn-secondary lg:hidden"
          >
            <SlidersHorizontal className="h-4 w-4" />
            Filters
          </button>
          <div className="flex items-center gap-2">
            <label htmlFor="sort-select" className="text-xs font-semibold uppercase tracking-wide text-stone-500">
              Sort
            </label>
            <select
              id="sort-select"
              value={sort}
              onChange={(e) => setSearchParams(new URLSearchParams({ sort: e.target.value }))}
              className="input-field w-auto py-2 pr-8"
            >
              <option value="newest">Newest</option>
              <option value="featured">Featured</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
              <option value="name_asc">Name: A–Z</option>
            </select>
          </div>
        </div>
      </div>

      {mobileFiltersOpen && (
        <div className="mt-5 rounded-2xl border border-stone-200 bg-white p-5 lg:hidden">
          {filtersContent}
        </div>
      )}

      <div className="mt-8 grid gap-8 lg:grid-cols-[240px_1fr]">
        <aside className="hidden lg:block">{filtersContent}</aside>

        <div>
          {error && <Alert variant="error">{error}</Alert>}

          {loading ? (
            <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <SkeletonCard key={i} />
              ))}
            </div>
          ) : products.length === 0 ? (
            <EmptyState
              icon={<PackageSearch className="h-8 w-8" />}
              title="No products found"
              description="Try adjusting your search terms, price range, or category filters."
              action={
                <button type="button" onClick={clearAll} className="btn-primary">
                  Clear filters
                </button>
              }
            />
          ) : (
            <>
              <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
                {products.map((product, idx) => (
                  <ProductCard key={`${product.id}-${idx}`} product={product} />
                ))}
              </div>
              <Pagination
                page={page}
                totalPages={totalPages}
                onPageChange={(nextPage) => updateParams({ page: String(nextPage) }, false)}
              />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
