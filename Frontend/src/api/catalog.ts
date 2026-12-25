import { apiRequest } from "./client";
import type { Category, PaginatedResponse, ProductCard, ProductDetail } from "../types";

export interface ProductQueryParams {
  search?: string;
  category?: string;
  min_price_cents?: number;
  max_price_cents?: number;
  in_stock?: boolean;
  featured?: boolean;
  sort?: string;
  page?: number;
  page_size?: number;
}

export const catalogApi = {
  listCategories() {
    return apiRequest<Category[]>("/categories");
  },
  listProducts(params: ProductQueryParams = {}) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") {
        qs.set(k, String(v));
      }
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return apiRequest<PaginatedResponse<ProductCard>>(`/products${suffix}`);
  },
  getProduct(slug: string) {
    return apiRequest<ProductDetail>(`/products/${encodeURIComponent(slug)}`);
  },
};
