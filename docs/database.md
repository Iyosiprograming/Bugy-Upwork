# Database Schema & Engine Support

All schema changes are managed with **Alembic** (`Backend/alembic/versions/`). Tables are never auto-created at runtime in production.

## Core Tables

| Table | Purpose | Key Constraints / Indexes |
| --- | --- | --- |
| `users` | Customer & admin accounts | Unique `email`, check `role IN ('customer','admin')` |
| `addresses` | Saved customer shipping addresses | FK `user_id -> users.id` (`CASCADE`) |
| `refresh_tokens` | Hashed JWT refresh token store for rotation/revocation | Unique `token_hash`, FK `user_id` |
| `categories` | Product categories | Unique `name`, unique `slug` |
| `products` | Base catalog items | Unique `slug`, FK `category_id` (`RESTRICT`), `base_price_cents >= 0` |
| `product_variants` | Purchasable SKUs (color/size/price/stock) | Unique `sku`, `price_cents >= 0`, `stock_quantity >= 0` |
| `product_images` | Product gallery URLs | FK `product_id` (`CASCADE`) |
| `inventory_movements` | Immutable stock change ledger | Check constraint on `reason`, composite `(variant_id, created_at)` index |
| `carts` | Persistent authenticated or guest shopping carts | Exclusive owner check (`user_id` XOR `guest_token`), unique on both |
| `cart_items` | Line items inside a cart | Unique `(cart_id, variant_id)`, `quantity > 0` |
| `coupons` | Promo code rules | Unique `code`, check constraints on type, values, usage count |
| `coupon_redemptions` | Per-order coupon usage audit | Unique `order_id`, composite `(coupon_id, user_id)` index |
| `orders` | Order header, snapshots, totals & lifecycle state | Unique `order_number`, status/money check constraints, `idempotency_key` index |
| `order_items` | Immutable line-item snapshots | `quantity > 0`, non-negative money checks |
| `order_status_history` | Order lifecycle audit trail | FK `order_id` (`CASCADE`) |
| `return_requests` | Customer cancellation & return requests | Check on `request_type`, `status`, non-negative refund |
| `payments` | Payment attempts & simulated flag | Unique `provider_reference`, check on `status` |
| `payment_events` | Webhook delivery log & deduplication | Unique `(provider, provider_event_id)` |

## PostgreSQL vs SQLite

- **PostgreSQL (recommended):** Supports true concurrent connections, `SELECT ... FOR UPDATE` row-level locks, MVCC transactions, and strict typing. Use PostgreSQL to reproduce and verify concurrency/locking fixes.
- **SQLite (lightweight dev):** Enabled via `DATABASE_URL=sqlite:///...`. On connect, the backend enables `PRAGMA foreign_keys=ON`, `PRAGMA busy_timeout=5000`, and `PRAGMA journal_mode=WAL`. SQLite serializes writes at the database file level and ignores `FOR UPDATE`, so it is **not** a substitute for PostgreSQL concurrency tests.
