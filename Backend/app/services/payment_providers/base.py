from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PaymentResult:
    provider: str
    provider_reference: str
    status: str  # pending, processing, succeeded, failed, refunded
    is_simulated: bool
    card_last4: str | None = None
    card_brand: str | None = None
    failure_code: str | None = None
    failure_message: str | None = None


class PaymentProvider(ABC):
    name: str
    is_simulated: bool

    @abstractmethod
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
        raise NotImplementedError

    @abstractmethod
    def refund(self, *, provider_reference: str, amount_cents: int, currency: str) -> PaymentResult:
        raise NotImplementedError

    @abstractmethod
    def verify_webhook_signature(self, payload: bytes, signature: str | None) -> bool:
        raise NotImplementedError
