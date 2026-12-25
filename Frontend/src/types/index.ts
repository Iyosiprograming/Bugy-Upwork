export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  phone?: string | null;
  role: "customer" | "admin";
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface Address {
  id: string;
  user_id: string;
  label: string;
  recipient_name: string;
  line1: string;
  line2?: string | null;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  phone?: string | null;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description: string;
  image_url?: string | null;
  sort_order: number;
  is_active: boolean;
  product_count: number;
}

export interface ProductImage {
  id: string;
  url: string;
  alt_text: string;
  sort_order: number;
  is_primary: boolean;
}

export interface ProductVariant {
  id: string;
  product_id: string;
  sku: string;
  title: string;
  color?: string | null;
  color_hex?: string | null;
  size?: string | null;
  price_cents: number;
  stock_quantity: number;
  low_stock_threshold: number;
  image_url?: string | null;
  sort_order: number;
  is_active: boolean;
}

export interface ProductCard {
  id: string;
  name: string;
  slug: string;
  short_description: string;
  brand: string;
  category_id: string;
  category_name: string;
  category_slug: string;
  base_price_cents: number;
  compare_at_price_cents?: number | null;
  min_price_cents: number;
  max_price_cents: number;
  primary_image_url?: string | null;
  total_stock: number;
  in_stock: boolean;
  is_featured: boolean;
  is_active: boolean;
  variant_count: number;
  default_variant_id?: string | null;
  colors: string[];
}

export interface ProductDetail {
  id: string;
  category_id: string;
  category_name: string;
  category_slug: string;
  name: string;
  slug: string;
  short_description: string;
  description: string;
  brand: string;
  base_price_cents: number;
  compare_at_price_cents?: number | null;
  material?: string | null;
  dimensions?: string | null;
  weight_grams?: number | null;
  is_featured: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  images: ProductImage[];
  variants: ProductVariant[];
  related_products: ProductCard[];
}

export interface CartItem {
  id: string;
  variant_id: string;
  product_id: string;
  product_name: string;
  product_slug: string;
  variant_title: string;
  sku: string;
  color?: string | null;
  size?: string | null;
  image_url?: string | null;
  quantity: number;
  unit_price_cents: number;
  previous_unit_price_cents: number;
  price_changed: boolean;
  line_total_cents: number;
  stock_quantity: number;
  is_available: boolean;
  availability_issue?: string | null;
}

export interface Cart {
  id: string;
  guest_token?: string | null;
  item_count: number;
  currency: string;
  subtotal_cents: number;
  discount_cents: number;
  shipping_cents: number;
  tax_cents: number;
  total_cents: number;
  free_shipping_threshold_cents: number;
  amount_to_free_shipping_cents: number;
  applied_coupon_code?: string | null;
  coupon_discount_type?: string | null;
  coupon_message?: string | null;
  coupon_valid: boolean;
  coupon_min_order_cents?: number | null;
  has_availability_issues: boolean;
  has_price_changes: boolean;
  items: CartItem[];
}

export type OrderStatus =
  | "pending_payment"
  | "payment_processing"
  | "paid"
  | "processing"
  | "shipped"
  | "delivered"
  | "cancelled"
  | "refunded";

export interface Payment {
  id: string;
  order_id: string;
  provider: string;
  provider_reference: string;
  is_simulated: boolean;
  status: string;
  amount_cents: number;
  currency: string;
  card_last4?: string | null;
  card_brand?: string | null;
  failure_code?: string | null;
  failure_message?: string | null;
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: string;
  product_id?: string | null;
  variant_id?: string | null;
  product_name: string;
  variant_title: string;
  sku: string;
  image_url?: string | null;
  quantity: number;
  unit_price_cents: number;
  line_total_cents: number;
}

export interface OrderStatusHistory {
  id: string;
  from_status?: string | null;
  to_status: string;
  actor_user_id?: string | null;
  note?: string | null;
  created_at: string;
}

export interface ReturnRequest {
  id: string;
  order_id: string;
  user_id: string;
  request_type: "cancellation" | "return";
  status: "requested" | "approved" | "rejected" | "completed";
  reason: string;
  refund_amount_cents: number;
  restock_items: boolean;
  admin_note?: string | null;
  resolved_at?: string | null;
  created_at: string;
}

export interface OrderSummary {
  id: string;
  order_number: string;
  user_id: string;
  status: OrderStatus;
  currency: string;
  subtotal_cents: number;
  discount_cents: number;
  shipping_cents: number;
  tax_cents: number;
  total_cents: number;
  item_count: number;
  coupon_code?: string | null;
  shipping_method: string;
  payment_status?: string | null;
  is_simulated_payment: boolean;
  created_at: string;
  paid_at?: string | null;
  shipped_at?: string | null;
  delivered_at?: string | null;
}

export interface OrderDetail {
  id: string;
  order_number: string;
  user_id: string;
  customer_email?: string | null;
  customer_name?: string | null;
  status: OrderStatus;
  currency: string;
  subtotal_cents: number;
  discount_cents: number;
  shipping_cents: number;
  tax_cents: number;
  total_cents: number;
  coupon_code?: string | null;
  shipping_method: string;
  ship_recipient_name: string;
  ship_line1: string;
  ship_line2?: string | null;
  ship_city: string;
  ship_state: string;
  ship_postal_code: string;
  ship_country: string;
  ship_phone?: string | null;
  tracking_carrier?: string | null;
  tracking_number?: string | null;
  customer_note?: string | null;
  created_at: string;
  updated_at: string;
  paid_at?: string | null;
  shipped_at?: string | null;
  delivered_at?: string | null;
  cancelled_at?: string | null;
  refunded_at?: string | null;
  items: OrderItem[];
  status_history: OrderStatusHistory[];
  payments: Payment[];
  return_requests: ReturnRequest[];
}

export interface CheckoutQuote {
  subtotal_cents: number;
  discount_cents: number;
  shipping_cents: number;
  tax_cents: number;
  total_cents: number;
  currency: string;
  coupon_code?: string | null;
  coupon_message?: string | null;
  shipping_method: string;
}

export interface CheckoutResponse {
  order: OrderDetail;
  payment?: Payment | null;
  payment_status?: string | null;
  message: string;
}

export interface Coupon {
  id: string;
  code: string;
  description: string;
  discount_type: "percentage" | "fixed_amount" | "free_shipping";
  discount_value: number;
  min_order_cents: number;
  max_discount_cents?: number | null;
  max_uses?: number | null;
  max_uses_per_user: number;
  times_used: number;
  starts_at?: string | null;
  expires_at?: string | null;
  is_active: boolean;
  created_at: string;
}

export interface DashboardStats {
  total_revenue_cents: number;
  paid_orders_count: number;
  total_orders_count: number;
  pending_orders_count: number;
  average_order_value_cents: number;
  total_customers: number;
  active_products_count: number;
  low_stock_variants_count: number;
  out_of_stock_variants_count: number;
  open_return_requests_count: number;
  revenue_by_status: Record<string, number>;
  orders_by_status: Record<string, number>;
  recent_orders: Array<{
    id: string;
    order_number: string;
    customer_name: string;
    status: string;
    total_cents: number;
    created_at: string;
  }>;
}

export interface InventoryItem {
  variant_id: string;
  product_id: string;
  product_name: string;
  variant_title: string;
  sku: string;
  category_name: string;
  price_cents: number;
  stock_quantity: number;
  low_stock_threshold: number;
  is_low_stock: boolean;
  is_active: boolean;
}

export interface InventoryMovement {
  id: string;
  variant_id: string;
  sku?: string | null;
  product_name?: string | null;
  variant_title?: string | null;
  delta: number;
  quantity_before: number;
  quantity_after: number;
  reason: string;
  reference_type?: string | null;
  reference_id?: string | null;
  note?: string | null;
  created_at: string;
}

export interface AdminCustomer {
  id: string;
  email: string;
  full_name: string;
  phone?: string | null;
  role: string;
  is_active: boolean;
  orders_count: number;
  lifetime_spent_cents: number;
  created_at: string;
}
