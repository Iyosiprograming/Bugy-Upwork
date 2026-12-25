import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ProductCard } from "../components/product/ProductCard";
import { ToastProvider } from "../context/ToastContext";
import { AuthProvider } from "../context/AuthContext";
import { CartProvider } from "../context/CartContext";
import type { ProductCard as ProductCardType } from "../types";

const sampleProduct: ProductCardType = {
  id: "prod-1",
  name: "Summit 28L Daypack",
  slug: "summit-28l-pack",
  short_description: "Clamshell weatherproof backpack.",
  brand: "Kestrel Goods",
  category_id: "cat-1",
  category_name: "Bags & Packs",
  category_slug: "bags-packs",
  base_price_cents: 18900,
  compare_at_price_cents: 21900,
  min_price_cents: 18900,
  max_price_cents: 19900,
  primary_image_url: "/images/products/summit-28l-pack.svg",
  total_stock: 15,
  in_stock: true,
  is_featured: true,
  is_active: true,
  variant_count: 3,
  default_variant_id: "var-1",
  colors: ["Obsidian", "Slate Green"],
};

describe("ProductCard", () => {
  it("renders title, category, sale badge, and price", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <AuthProvider>
            <CartProvider>
              <ProductCard product={sampleProduct} />
            </CartProvider>
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );
    expect(screen.getByText("Summit 28L Daypack")).toBeInTheDocument();
    expect(screen.getByText("Bags & Packs")).toBeInTheDocument();
    expect(screen.getByText("Sale")).toBeInTheDocument();
    expect(screen.getByText("$189.00+")).toBeInTheDocument();
    expect(screen.getByText("3 options")).toBeInTheDocument();
  });

  it("displays sold out badge when out of stock", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <AuthProvider>
            <CartProvider>
              <ProductCard product={{ ...sampleProduct, in_stock: false, total_stock: 0 }} />
            </CartProvider>
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );
    expect(screen.getByText("Sold Out")).toBeInTheDocument();
  });
});
