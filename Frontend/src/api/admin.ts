import { apiRequest } from "./client";
import type {
  AdminCustomer,
  Category,
  Coupon,
  DashboardStats,
  InventoryItem,
  InventoryMovement,
  OrderDetail,
  OrderSummary,
  PaginatedResponse,
  ProductCard,
  ProductDetail,
  ProductVariant,
  ReturnRequest,
} from "../types";

export const adminApi = {
  getStats() {
    return apiRequest<DashboardStats>("/admin/stats");
  },
  listCategories() {
    return apiRequest<Category[]>("/admin/categories");
  },
  createCategory(payload: {
    name: string;
    slug: string;
    description: string;
    sort_order?: number;
    is_active?: boolean;
  }) {
    return apiRequest<Category>("/admin/categories", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  updateCategory(id: string, payload: Partial<Category>) {
    return apiRequest<Category>(`/admin/categories/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  listProducts(params: { search?: string; category?: string; page?: number; page_size?: number } = {}) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "") qs.set(k, String(v));
    });
    return apiRequest<PaginatedResponse<ProductCard>>(`/admin/products?${qs.toString()}`);
  },
  createProduct(payload: Record<string, unknown>) {
    return apiRequest<ProductDetail>("/admin/products", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  updateProduct(id: string, payload: Record<string, unknown>) {
    return apiRequest<ProductDetail>(`/admin/products/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  addVariant(productId: string, payload: Record<string, unknown>) {
    return apiRequest<ProductVariant>(`/admin/products/${productId}/variants`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  updateVariant(variantId: string, payload: Record<string, unknown>) {
    return apiRequest<ProductVariant>(`/admin/variants/${variantId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  listInventory(params: { low_stock_only?: boolean; search?: string } = {}) {
    const qs = new URLSearchParams();
    if (params.low_stock_only) qs.set("low_stock_only", "true");
    if (params.search) qs.set("search", params.search);
    return apiRequest<InventoryItem[]>(`/admin/inventory?${qs.toString()}`);
  },
  adjustInventory(
    variantId: string,
    payload: { delta: number; reason: "manual_adjustment" | "restock_delivery" | "damage_writeoff"; note?: string },
  ) {
    return apiRequest<ProductVariant>(`/admin/inventory/${variantId}/adjust`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  listMovements(variantId?: string) {
    const qs = variantId ? `?variant_id=${encodeURIComponent(variantId)}` : "";
    return apiRequest<InventoryMovement[]>(`/admin/inventory/movements${qs}`);
  },
  listOrders(params: { status?: string; search?: string; page?: number } = {}) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "") qs.set(k, String(v));
    });
    return apiRequest<PaginatedResponse<OrderSummary>>(`/admin/orders?${qs.toString()}`);
  },
  getOrder(id: string) {
    return apiRequest<OrderDetail>(`/admin/orders/${id}`);
  },
  updateOrderStatus(
    id: string,
    payload: { status: string; note?: string; tracking_carrier?: string; tracking_number?: string },
  ) {
    return apiRequest<OrderDetail>(`/admin/orders/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  listCoupons() {
    return apiRequest<Coupon[]>("/admin/coupons");
  },
  createCoupon(payload: Record<string, unknown>) {
    return apiRequest<Coupon>("/admin/coupons", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  updateCoupon(id: string, payload: Record<string, unknown>) {
    return apiRequest<Coupon>(`/admin/coupons/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
  listCustomers() {
    return apiRequest<AdminCustomer[]>("/admin/customers");
  },
  listReturns(status?: string) {
    const qs = status ? `?status=${encodeURIComponent(status)}` : "";
    return apiRequest<ReturnRequest[]>(`/admin/returns${qs}`);
  },
  resolveReturn(
    id: string,
    payload: { status: "approved" | "rejected" | "completed"; admin_note?: string; restock_items?: boolean },
  ) {
    return apiRequest<ReturnRequest>(`/admin/returns/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },
};
