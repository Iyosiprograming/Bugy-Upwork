# Kestrel Goods — Production-Style E-Commerce Platform & Debugging Challenge

> **⚠️ Important Local Development Notice:**
> This application is intentionally built as a realistic software engineering **debugging challenge** containing synthetic seed data, a simulated local payment gateway, and **12 deliberate defects** documented in [`bug.txt`](./bug.txt). **Do NOT deploy this codebase to production or accept real customer data/payments until every issue in `bug.txt` has been investigated and fixed.**

Kestrel Goods is a modular-monolith e-commerce platform for everyday carry, workspace hardware, insulated drinkware, travel organizers, camp essentials, and apparel accessories.

## Tech Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router v6
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, REST API (`/api/v1`)
- **Databases:** PostgreSQL 16 (primary production & concurrency testing) + SQLite (lightweight local development)
- **Migrations:** Alembic
- **Testing:** Pytest, HTTPX, Vitest, React Testing Library, Playwright
- **Tooling:** Docker, Docker Compose, GitHub Actions

## Repository Structure

```text
.
├── Backend/                 # FastAPI modular monolith, Alembic migrations, seed script, Pytest suite
├── Frontend/                # React + TypeScript storefront & admin console, Vitest & Playwright tests
├── docs/
│   ├── architecture.md      # Modular monolith design & layer boundaries
│   ├── database.md          # Relational schema, constraints, money handling & PG vs SQLite notes
│   └── api.md               # REST API v1 contract summary
├── .github/workflows/ci.yml # CI pipeline (PostgreSQL migrations, Pytest, Typecheck, Vitest, Build)
├── docker-compose.yml       # PostgreSQL + Backend + Frontend
├── docker-compose.sqlite.yml# Lightweight SQLite + Backend + Frontend
├── .env.example             # Environment variable reference
└── bug.txt                  # Your 12 real-world debugging challenge tickets (no solutions!)
```

## Quick Start (Local Development)

### 1. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` to choose **either** PostgreSQL (recommended for concurrency/locking behavior) or SQLite (fast local dev):

```env
# PostgreSQL:
DATABASE_URL=postgresql+psycopg://kestrel:kestrel_dev@localhost:5432/kestrel_goods

# SQLite (alternative lightweight local dev):
# DATABASE_URL=sqlite:///./kestrel_dev.db
```

### 2. Start PostgreSQL (Optional — Skip if using SQLite)

```bash
docker compose up -d postgres
```

> **Note on PostgreSQL vs SQLite:** SQLite is provided strictly for lightweight local development. Always use PostgreSQL when testing concurrent checkouts, row-level locking, transaction isolation, and production-specific database behavior.

### 3. Backend Setup, Migrations & Seed Data

```bash
cd Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Apply Alembic migrations
alembic upgrade head

# Generate offline studio SVG product assets (already committed under Frontend/public/images/)
python scripts/generate_assets.py

# Populate deterministic synthetic seed data (idempotent)
python -m app.seed

# Start FastAPI server (auto-reload)
uvicorn app.main:app --reload --port 8000
```

Interactive OpenAPI documentation is served at:
- Swagger UI: `http://127.0.0.1:8000/api/v1/docs`
- ReDoc: `http://127.0.0.1:8000/api/v1/redoc`

### 4. Frontend Setup

```bash
cd Frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` requests directly to `http://127.0.0.1:8000`.

### 5. Running with Docker Compose

**With PostgreSQL (recommended):**
```bash
docker compose up --build
```
- Storefront & Admin: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/v1/health`

**With SQLite (lightweight):**
```bash
docker compose -f docker-compose.sqlite.yml up --build
```

## Synthetic Development Accounts

All seeded accounts use `.example` domains and synthetic data only.

| Role | Email | Password | Notes |
| --- | --- | --- | --- |
| Admin | `admin@kestrelgoods.example` | `AdminPass123!` | Full Admin Console access |
| Ops Admin | `ops@kestrelgoods.example` | `OpsPass123!` | Secondary admin account |
| Customer | `alex.rivera@kestrelgoods.example` | `CustomerPass123!` | Saved addresses, saved cart, orders |
| Customer | `jordan.lee@kestrelgoods.example` | `CustomerPass123!` | Orders in multiple states |
| Customer | `maya.patel@kestrelgoods.example` | `CustomerPass123!` | Refunded order & return history |
| Customer | `sam.chen@kestrelgoods.example` | `CustomerPass123!` | Clean account for checkout tests |
| Customer | `taylor.brooks@kestrelgoods.example` | `CustomerPass123!` | Delivered order with open return request |

### Sample Promo Codes

- `WELCOME10` — 10% off orders over \$40
- `SAVE20` — 20% off orders over \$100 (up to \$80 off)
- `FLAT15` — \$15 off orders over \$75
- `FREESHIP` — Free standard shipping over \$50
- `LIMITED1` — Single-use \$25 voucher (`max_uses = 1`, min order \$30)
- `EXPIRED50` — Expired promotion (for validation testing)

### Simulated Payment Outcomes

No real payment charges ever occur in default mode (`PAYMENT_PROVIDER=simulated`). Every payment is marked `is_simulated = true`:
- Test card `•••• 4242` / outcome `succeed` → Immediate approval (`paid`)
- Test card `•••• 0002` / outcome `fail` → Declined payment (`failed`)
- Test card `•••• 0001` / outcome `pending` → Pending async webhook confirmation (`payment_processing`)

## Running Tests

### Backend Tests (Pytest + HTTPX)
```bash
cd Backend
source .venv/bin/activate
pytest
```

### Frontend Unit & Component Tests (Vitest + React Testing Library)
```bash
cd Frontend
npm run lint    # TypeScript typecheck
npm test        # Vitest unit/component tests
npm run build   # Production Vite build
```

### End-to-End Tests (Playwright)
Ensure both backend (migrated & seeded) and frontend servers are running, then:
```bash
cd Frontend
npx playwright install chromium   # one-time browser install
npm run test:e2e
```

## Debugging Challenges

Open [`bug.txt`](./bug.txt) for your ticket queue of **12 realistic e-commerce engineering bugs** spanning frontend state management, backend business logic, database consistency/concurrency, authorization, and frontend/backend integration.

See also:
- [Backend Guide](./Backend/README.md)
- [Frontend Guide](./Frontend/README.md)
- [Architecture Overview](./docs/architecture.md)
- [Database Schema](./docs/database.md)
- [API Reference](./docs/api.md)
