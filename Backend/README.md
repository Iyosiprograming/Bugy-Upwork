# Backend Guide — Kestrel Goods API

Modular monolith built with **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2**, **Alembic**, **Argon2** (`pwdlib`), and **PyJWT**.

## Structure

- `app/main.py` — App factory, CORS, request IDs, structured logging, security headers, global error handlers.
- `app/config.py` — Pydantic Settings reading `.env` (supports PostgreSQL & SQLite switching).
- `app/database.py` — SQLAlchemy 2.0 engine/session factory (enables SQLite foreign keys, busy timeout, and WAL mode).
- `app/models/` — Relational models using exact integer cents (`MoneyCents`) for all monetary fields.
- `app/schemas/` — Request/response DTOs and validation constraints.
- `app/repositories/` — Reusable query helpers.
- `app/services/` — Core business logic (auth, catalog, inventory ledger, pricing, coupons, carts, orders FSM, payment providers, admin analytics).
- `app/api/v1/` — Versioned REST routers mounted under `/api/v1`.
- `app/seed.py` — Deterministic, idempotent seed script (`python -m app.seed`).

## Common Commands

```bash
# Run migrations
alembic upgrade head

# Create a new migration
alembic revision --autogenerate -m "describe change"

# Roll back one migration
alembic downgrade -1

# Populate / refresh synthetic seed data
python -m app.seed

# Switch to SQLite temporarily
DATABASE_URL=sqlite:///./kestrel_dev.db alembic upgrade head
DATABASE_URL=sqlite:///./kestrel_dev.db python -m app.seed
DATABASE_URL=sqlite:///./kestrel_dev.db uvicorn app.main:app --reload

# Run tests
pytest
```
