# Architecture Overview

Kestrel Goods is structured as a **modular monolith** to keep domain boundaries clean without premature microservice overhead.

## High-Level Flow

```text
React SPA (Storefront & Admin)
        │  HTTP JSON + Bearer JWT + X-Guest-Cart-Token
        ▼
FastAPI REST API (/api/v1)
  ├── Middleware: Request ID, Structured Logs, Security Headers, Rate Limiter
  ├── Routers (app/api/v1/*): Validation, Auth Dependencies, HTTP Semantics
  ├── Services (app/services/*): Business Rules, State Machines, Pricing, Payments
  └── Repositories (app/repositories/*): SQLAlchemy 2.0 Queries
        │
        ▼
PostgreSQL 16 (production / concurrency)  OR  SQLite (local dev)
```

## Key Architectural Decisions

1. **Integer Cents for Money:** Every price, subtotal, discount, tax, shipping charge, and payment amount is stored as exact integer minor units (`BigInteger` on PostgreSQL, `Integer` on SQLite). Percentage calculations (discounts, tax in basis points) use Python `Decimal` with `ROUND_HALF_UP`. Floating-point arithmetic is never used for financial state.
2. **Server-Authoritative Totals & Validation:** The frontend submits variant IDs, quantities, coupon codes, and shipping preferences—never prices or totals. All prices, stock checks, coupon eligibility, shipping thresholds, and tax calculations are recomputed server-side.
3. **Immutable Snapshots & Ledgers:**
   - `order_items` snapshots product name, variant title, SKU, and unit price at purchase time.
   - `orders` snapshots the shipping address at purchase time.
   - `inventory_movements` records every stock mutation with `before`, `after`, `delta`, `reason`, and reference metadata.
   - `order_status_history` logs every lifecycle transition.
4. **Payment Provider Abstraction:** `PaymentProvider` defines `charge`, `refund`, and `verify_webhook_signature`. `SimulatedPaymentProvider` is the default (`is_simulated=True`) and `StripeSandboxProvider` refuses live `sk_live_*` keys.
5. **Webhook Verification & Logging:** Incoming payment webhooks validate HMAC-SHA256 signatures and log provider events in `payment_events`.
