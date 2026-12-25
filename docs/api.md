# REST API v1 Reference

Base URL: `/api/v1`  
Interactive OpenAPI docs: `/api/v1/docs`

## Conventions

- All money values end in `_cents` and are integers (e.g., `18900` = `$189.00`).
- Authentication uses `Authorization: Bearer <access_token>`.
- Guest carts use `X-Guest-Cart-Token: <token>`.
- Error responses use a consistent envelope:
  ```json
  {
    "error": {
      "code": "string_code",
      "message": "Human readable message",
      "details": {},
      "request_id": "abc123def456"
    }
  }
  ```

## Endpoint Groups

### Health
- `GET /health`

### Authentication & Users
- `POST /auth/register` (merges guest cart if `X-Guest-Cart-Token` provided)
- `POST /auth/login` (merges guest cart if `X-Guest-Cart-Token` provided)
- `POST /auth/refresh` (rotates refresh token)
- `POST /auth/logout` (revokes refresh token)
- `GET /auth/me`
- `GET /users/me` · `PATCH /users/me` · `POST /users/me/password`
- `GET /users/me/addresses` · `POST /users/me/addresses` · `PATCH /users/me/addresses/{id}` · `DELETE /users/me/addresses/{id}`

### Catalog
- `GET /categories`
- `GET /products` (`search`, `category`, `min_price_cents`, `max_price_cents`, `in_stock`, `featured`, `sort`, `page`, `page_size`)
- `GET /products/{slug}`

### Shopping Cart & Coupons
- `GET /cart` (`shipping_method=standard|express`)
- `POST /cart/items`
- `PATCH /cart/items/{item_id}`
- `DELETE /cart/items/{item_id}`
- `DELETE /cart`
- `POST /cart/coupon` · `DELETE /cart/coupon`
- `POST /coupons/validate`

### Checkout, Orders & Payments
- `POST /checkout/quote`
- `POST /checkout` (accepts `Idempotency-Key` header)
- `GET /orders` (`status`, `page`, `page_size`)
- `GET /orders/{order_id}`
- `POST /orders/{order_id}/cancel`
- `POST /orders/{order_id}/returns`
- `POST /payments/process`
- `POST /payments/webhooks/{provider_name}` (expects `X-Webhook-Signature` HMAC-SHA256)
- `POST /payments/simulate-webhook` (admin helper)

### Admin Console (`role=admin` required)
- `GET /admin/stats`
- `GET/POST/PATCH /admin/categories`
- `GET/POST/PATCH /admin/products`, `POST /admin/products/{id}/variants`, `PATCH /admin/variants/{id}`
- `GET /admin/inventory`, `POST /admin/inventory/{variant_id}/adjust`, `GET /admin/inventory/movements`
- `GET /admin/orders`, `GET /admin/orders/{id}`, `PATCH /admin/orders/{id}/status`
- `GET/POST/PATCH /admin/coupons`
- `GET /admin/customers`
- `GET /admin/returns`, `PATCH /admin/returns/{id}`
