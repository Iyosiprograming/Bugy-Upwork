import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from app.config import get_settings


def test_webhook_signature_and_idempotency(
    client: TestClient, customer_headers: dict[str, str], admin_headers: dict[str, str]
):
    product = client.get("/api/v1/products/alpine-32oz-flask").json()
    variant = next(v for v in product["variants"] if v["stock_quantity"] >= 5)
    client.post(
        "/api/v1/cart/items",
        headers=customer_headers,
        json={"variant_id": variant["id"], "quantity": 1},
    )
    checkout = client.post(
        "/api/v1/checkout",
        headers=customer_headers,
        json={
            "shipping_address": {
                "recipient_name": "Sam Chen",
                "line1": "1540 Blake St",
                "city": "Denver",
                "state": "CO",
                "postal_code": "80202",
                "country": "US",
            },
            "payment_outcome": "pending",
            "card_last4": "0001",
        },
    ).json()
    assert checkout["payment_status"] == "pending"
    assert checkout["order"]["status"] == "payment_processing"
    provider_ref = checkout["payment"]["provider_reference"]

    payload = {
        "event_id": "evt_test_0001",
        "event_type": "payment.succeeded",
        "provider_reference": provider_ref,
    }
    raw = json.dumps(payload).encode("utf-8")

    # Invalid signature must be rejected
    bad_sig = client.post(
        "/api/v1/payments/webhooks/simulated",
        content=raw,
        headers={"Content-Type": "application/json", "X-Webhook-Signature": "bad"},
    )
    assert bad_sig.status_code == 401

    secret = get_settings().payment_webhook_secret.encode("utf-8")
    sig = hmac.new(secret, raw, hashlib.sha256).hexdigest()
    ok = client.post(
        "/api/v1/payments/webhooks/simulated",
        content=raw,
        headers={"Content-Type": "application/json", "X-Webhook-Signature": sig},
    )
    assert ok.status_code == 200
    assert ok.json()["duplicate"] is False

    # Replayed event is safely deduplicated
    dup = client.post(
        "/api/v1/payments/webhooks/simulated",
        content=raw,
        headers={"Content-Type": "application/json", "X-Webhook-Signature": sig},
    )
    assert dup.status_code == 200
    assert dup.json()["duplicate"] is True

    order = client.get(f"/api/v1/admin/orders/{checkout['order']['id']}", headers=admin_headers).json()
    assert order["status"] == "paid"
