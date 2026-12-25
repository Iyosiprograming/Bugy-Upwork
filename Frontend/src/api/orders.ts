import { apiRequest } from "./client";
import type {
  CheckoutQuote,
  CheckoutResponse,
  OrderDetail,
  OrderSummary,
  PaginatedResponse,
  Payment,
  ReturnRequest,
} from "../types";

export const ordersApi = {
  quote(payload: { shipping_method: "standard" | "express"; coupon_code?: string | null }) {
    return apiRequest<CheckoutQuote>("/checkout/quote", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  checkout(
    payload: {
      address_id?: string;
      shipping_address?: {
        recipient_name: string;
        line1: string;
        line2?: string | null;
        city: string;
        state: string;
        postal_code: string;
        country: string;
        phone?: string | null;
      };
      shipping_method: "standard" | "express";
      coupon_code?: string | null;
      customer_note?: string | null;
      payment_outcome: "succeed" | "fail" | "pending";
      card_last4: string;
    },
    idempotencyKey: string,
  ) {
    return apiRequest<CheckoutResponse>("/checkout", {
      method: "POST",
      headers: { "X-Idempotency-Key": idempotencyKey },
      body: JSON.stringify(payload),
    });
  },
  listOrders(page = 1, status?: string) {
    const qs = new URLSearchParams({ page: String(page), page_size: "10" });
    if (status) qs.set("status", status);
    return apiRequest<PaginatedResponse<OrderSummary>>(`/orders?${qs.toString()}`);
  },
  getOrder(orderId: string) {
    return apiRequest<OrderDetail>(`/orders/${orderId}`);
  },
  cancelOrder(orderId: string, reason?: string) {
    return apiRequest<OrderDetail>(`/orders/${orderId}/cancel`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
  },
  createReturn(orderId: string, payload: { request_type: "cancellation" | "return"; reason: string }) {
    return apiRequest<ReturnRequest>(`/orders/${orderId}/returns`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  retryPayment(payload: { order_id: string; outcome: "succeed" | "fail" | "pending"; card_last4: string }) {
    return apiRequest<Payment>("/payments/process", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};
