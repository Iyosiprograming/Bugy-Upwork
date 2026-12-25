import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, RotateCcw, ShieldCheck, Truck } from "lucide-react";
import { catalogApi } from "../api/catalog";
import type { Category, ProductCard as ProductCardType } from "../types";
import { ProductCard } from "../components/product/ProductCard";
import { SkeletonCard } from "../components/ui";

export function HomePage() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [featured, setFeatured] = useState<ProductCardType[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      catalogApi.listCategories(),
      catalogApi.listProducts({ featured: true, page_size: 8, sort: "featured" }),
    ])
      .then(([cats, prods]) => {
        setCategories(cats);
        setFeatured(prods.items);
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden bg-forest-900">
        <img
          src="/images/hero-kestrel.svg"
          alt="Kestrel Goods everyday carry collection"
          className="absolute inset-0 h-full w-full object-cover object-right opacity-95"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-forest-900/95 via-forest-900/80 to-transparent" />
        <div className="container-page relative z-10 py-20 sm:py-28 lg:py-32">
          <div className="max-w-xl">
            <span className="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-sand-100">
              Winter Field Collection
            </span>
            <h1 className="mt-5 font-display text-4xl font-extrabold leading-tight tracking-tight text-white sm:text-5xl">
              Gear engineered for quieter daily transit.
            </h1>
            <p className="mt-4 text-base leading-relaxed text-sand-100/85 sm:text-lg">
              Weatherproof packs, tactile desk hardware, vacuum-insulated drinkware, and packable
              camp essentials built with honest materials and repairable construction.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/products"
                className="inline-flex items-center gap-2 rounded-xl bg-terracotta-500 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-terracotta-600"
              >
                Shop All Goods
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/products?category=bags-packs"
                className="inline-flex items-center gap-2 rounded-xl border border-white/30 bg-white/10 px-6 py-3 text-sm font-semibold text-white backdrop-blur transition hover:bg-white/20"
              >
                Explore Packs
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Value props */}
      <section className="border-b border-stone-200/80 bg-white">
        <div className="container-page grid gap-6 py-8 sm:grid-cols-3">
          <div className="flex items-start gap-3">
            <Truck className="mt-0.5 h-5 w-5 shrink-0 text-forest-800" />
            <div>
              <p className="text-sm font-semibold text-stone-900">Free Shipping Over $75</p>
              <p className="text-xs text-stone-500">Fast carbon-neutral standard delivery across the US.</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-forest-800" />
            <div>
              <p className="text-sm font-semibold text-stone-900">5-Year Repair Warranty</p>
              <p className="text-xs text-stone-500">Zippers, straps, and hardware covered on every pack.</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <RotateCcw className="mt-0.5 h-5 w-5 shrink-0 text-forest-800" />
            <div>
              <p className="text-sm font-semibold text-stone-900">30-Day Hassle-Free Returns</p>
              <p className="text-xs text-stone-500">Request cancellations or returns right from your order page.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Categories */}
      <section className="container-page mt-16">
        <div className="flex items-end justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-terracotta-500">Collections</p>
            <h2 className="mt-1 font-display text-2xl font-bold text-stone-900 sm:text-3xl">
              Shop by Category
            </h2>
          </div>
          <Link to="/products" className="text-sm font-semibold text-forest-800 hover:underline">
            View catalog →
          </Link>
        </div>

        <div className="mt-7 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {categories.map((cat) => (
            <Link
              key={cat.id}
              to={`/products?category=${cat.slug}`}
              className="group relative overflow-hidden rounded-2xl border border-stone-200 bg-forest-900 shadow-sm"
            >
              <img
                src={cat.image_url || "/images/hero-kestrel.svg"}
                alt={cat.name}
                className="h-48 w-full object-cover transition duration-300 group-hover:scale-105"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/35 to-transparent" />
              <div className="absolute bottom-0 left-0 right-0 p-5 text-white">
                <div className="flex items-end justify-between">
                  <div>
                    <h3 className="font-display text-lg font-bold">{cat.name}</h3>
                    <p className="mt-0.5 text-xs text-sand-100/80">{cat.product_count} products</p>
                  </div>
                  <ArrowRight className="h-5 w-5 transition group-hover:translate-x-1" />
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured products */}
      <section className="container-page mt-20">
        <div className="flex items-end justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-terracotta-500">Highlights</p>
            <h2 className="mt-1 font-display text-2xl font-bold text-stone-900 sm:text-3xl">
              Featured Gear
            </h2>
          </div>
          <Link to="/products?featured=true" className="text-sm font-semibold text-forest-800 hover:underline">
            See all featured →
          </Link>
        </div>

        <div className="mt-7 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {loading
            ? Array.from({ length: 8 }).map((_, idx) => <SkeletonCard key={idx} />)
            : featured.map((product) => <ProductCard key={product.id} product={product} />)}
        </div>
      </section>

      {/* Promo banner */}
      <section className="container-page mt-20">
        <div className="overflow-hidden rounded-3xl bg-forest-800 px-8 py-12 text-white sm:flex sm:items-center sm:justify-between sm:px-12">
          <div className="max-w-lg">
            <p className="text-xs font-bold uppercase tracking-widest text-amber-300">Member Offer</p>
            <h2 className="mt-2 font-display text-2xl font-bold sm:text-3xl">
              Take 20% off orders over $100
            </h2>
            <p className="mt-2 text-sm text-sand-100/80">
              Use code <code className="rounded bg-white/15 px-1.5 py-0.5 font-mono text-white">SAVE20</code> at
              checkout, or <code className="rounded bg-white/15 px-1.5 py-0.5 font-mono text-white">WELCOME10</code> on
              your first order over $40.
            </p>
          </div>
          <Link
            to="/products"
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 text-sm font-bold text-forest-900 transition hover:bg-sand-100 sm:mt-0"
          >
            Start Shopping
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>
    </div>
  );
}
