from app.config import get_settings
from app.services.payment_providers.base import PaymentProvider
from app.services.payment_providers.simulated import SimulatedPaymentProvider
from app.services.payment_providers.stripe_sandbox import StripeSandboxProvider


def get_payment_provider() -> PaymentProvider:
    settings = get_settings()
    if settings.payment_provider == "stripe_sandbox" and settings.stripe_secret_key:
        return StripeSandboxProvider()
    return SimulatedPaymentProvider()
