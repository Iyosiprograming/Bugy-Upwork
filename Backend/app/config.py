from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Kestrel Goods API"
    app_env: Literal["development", "testing", "staging", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Database: PostgreSQL in production, SQLite for lightweight local dev
    database_url: str = "sqlite:///./kestrel_dev.db"
    db_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Authentication & Security
    jwt_secret_key: str = "dev-only-insecure-secret-change-me-in-production-32bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # Payments (simulated by default; stripe sandbox optional)
    payment_provider: Literal["simulated", "stripe_sandbox"] = "simulated"
    payment_webhook_secret: str = "dev-webhook-secret-change-me"
    stripe_secret_key: str | None = None
    stripe_webhook_secret: str | None = None

    # Business rules
    currency: str = "USD"
    tax_rate_bps: int = 825  # 8.25% represented in basis points (100 bps = 1%)
    standard_shipping_cents: int = 895  # $8.95
    express_shipping_cents: int = 1995  # $19.95
    free_shipping_threshold_cents: int = 7500  # $75.00

    # Rate limiting (requests per window)
    rate_limit_enabled: bool = True
    auth_rate_limit_per_minute: int = 20
    checkout_rate_limit_per_minute: int = 30

    # Logging
    log_level: str = "INFO"
    log_json: bool = False

    # Optional seed admin credentials (never use defaults in production)
    seed_admin_email: str = "admin@kestrelgoods.example"
    seed_admin_password: str = "AdminPass123!"

    @field_validator("debug", mode="before")
    @classmethod
    def _parse_debug(cls, v: object) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.strip().lower() in {"1", "true", "yes", "on"}
        return False

    @field_validator("cors_origins")
    @classmethod
    def _strip_origins(cls, v: str) -> str:
        return v.strip()

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql") or self.database_url.startswith("postgres")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
