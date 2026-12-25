import hashlib
import hmac
import secrets

from app.config import get_settings
from app.services.payment_providers.base import PaymentProvider, PaymentResult


class SimulatedPaymentProvider(PaymentProvider):
    """Local simulated payment gateway for development and automated testing.

    All transactions processed by this provider are clearly marked is_simulated=True
    and never represent real financial charges.
    """

    name = "simulated"
    is_simulated = True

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
        ref = f"sim_pi_{secrets.token_hex(12)}"
        effective_outcome = outcome
        if card_last4 == "0002":
            effective_outcome = "fail"
        elif card_last4 == "0001":
            effective_outcome = "pending"

        card_brand = "Visa (Test)" if card_last4.startswith("4") else "Test Card"

        if effective_outcome == "fail":
            return PaymentResult(
                provider=self.name,
                provider_reference=ref,
                status="failed",
                is_simulated=True,
                card_last4=card_last4,
                card_brand=card_brand,
                failure_code="card_declined",
                failure_message="Simulated decline: test payment was declined by the mock issuer.",
            )
        if effective_outcome == "pending":
            return PaymentResult(
                provider=self.name,
                provider_reference=ref,
                status="pending",
                is_simulated=True,
                card_last4=card_last4,
                card_brand=card_brand,
            )

        return PaymentResult(
            provider=self.name,
            provider_reference=ref,
            status="succeeded",
            is_simulated=True,
            card_last4=card_last4,
            card_brand=card_brand,
        )

    def refund(self, *, provider_reference: str, amount_cents: int, currency: str) -> PaymentResult:
        return PaymentResult(
            provider=self.name,
            provider_reference=provider_reference,
            status="refunded",
            is_simulated=True,
        )

    def verify_webhook_signature(self, payload: bytes, signature: str | None) -> bool:
        if not signature:
            return False
        secret = get_settings().payment_webhook_secret.encode("utf-8")
        expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
