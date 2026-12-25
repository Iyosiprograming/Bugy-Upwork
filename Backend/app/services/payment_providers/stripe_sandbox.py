import hmac
import hashlib

from app.config import get_settings
from app.errors import AppError
from app.services.payment_providers.base import PaymentProvider, PaymentResult


class StripeSandboxProvider(PaymentProvider):
    """Optional Stripe sandbox adapter. Refuses live keys to prevent real charges."""

    name = "stripe_sandbox"
    is_simulated = False

    def __init__(self) -> None:
        settings = get_settings()
        key = settings.stripe_secret_key or ""
        if not key.startswith("sk_test_"):
            raise AppError(
                "Stripe sandbox requires a valid test key starting with 'sk_test_'. Live keys are blocked.",
                status_code=500,
                code="payment_provider_misconfigured",
            )
        self._secret_key = key
        self._webhook_secret = settings.stripe_webhook_secret or ""

    def charge(
        self,
        *,
        order_number: str,
        amount_cents: int,
        currency: str,
        outcome: str = "succeed",
        card_last4: str = "4242",
        idempotency_key: str | None = None,
    ) -> PaymentResult:
        raise AppError(
            "Stripe SDK integration is optional and not installed in this local environment. Use PAYMENT_PROVIDER=simulated.",
            status_code=501,
            code="stripe_sandbox_not_enabled",
        )

    def refund(self, *, provider_reference: str, amount_cents: int, currency: str) -> PaymentResult:
        raise AppError(
            "Stripe SDK integration is optional and not enabled.",
            status_code=501,
            code="stripe_sandbox_not_enabled",
        )

    def verify_webhook_signature(self, payload: bytes, signature: str | None) -> bool:
        if not signature or not self._webhook_secret:
            return False
        expected = hmac.new(self._webhook_secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
