import { apiRequest } from "./client";
import type { Cart } from "../types";

export const cartApi = {
  getCart(shippingMethod: "standard" | "express" = "standard") {
    return apiRequest<Cart>(`/cart?shipping_method=${shippingMethod}`);
  },
  addItem(variant_id: string, quantity = 1) {
    return apiRequest<Cart>("/cart/items", {
      method: "POST",
      body: JSON.stringify({ variant_id, quantity }),
    });
  },
  updateItem(itemId: string, quantity: number) {
    return apiRequest<Cart>(`/cart/items/${itemId}`, {
      method: "PATCH",
      body: JSON.stringify({ quantity }),
    });
  },
  removeItem(itemId: string) {
    return apiRequest<Cart>(`/cart/items/${itemId}`, {
      method: "DELETE",
    });
  },
  clearCart() {
    return apiRequest<Cart>("/cart", {
      method: "DELETE",
    });
  },
  applyCoupon(code: string) {
    return apiRequest<Cart>("/cart/coupon", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
  },
  removeCoupon() {
    return apiRequest<Cart>("/cart/coupon", {
      method: "DELETE",
    });
  },
};
