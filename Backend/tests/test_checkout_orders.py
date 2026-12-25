from fastapi.testclient import TestClient


def _variant_with_stock(client: TestClient, slug: str, min_stock: int = 5) -> dict:
    p = client.get(f"/api/v1/products/{slug}").json()
    return next(v for v in p["variants"] if v["stock_quantity"] >= min_stock)


def test_checkout_quote_and_successful_order(client: TestClient, customer_headers: dict[str, str]):
    variant = _variant_with_stock(client, "courier-10l-sling")
    initial_stock = variant["stock_quantity"]

    client.post(
        "/api/v1/cart/items",
        headers=customer_headers,
        json={"variant_id": variant["id"], "quantity": 2},
    )

    quote = client.post(
        "/api/v1/checkout/quote",
        headers=customer_headers,
        json={"shipping_method": "standard", "coupon_code": "WELCOME10"},
    )
    assert quote.status_code == 200
    q = quote.json()
    assert q["subtotal_cents"] == variant["price_cents"] * 2
    assert q["discount_cents"] > 0
    assert q["total_cents"] == q["subtotal_cents"] - q["discount_cents"] + q["shipping_cents"] + q["tax_cents"]

    addresses = client.get("/api/v1/users/me/addresses", headers=customer_headers).json()
    checkout = client.post(
        "/api/v1/checkout",
        headers={**customer_headers, "Idempotency-Key": "test-checkout-key-001"},
        json={
            "address_id": addresses[0]["id"],
            "shipping_method": "standard",
            "coupon_code": "WELCOME10",
            "payment_outcome": "succeed",
            "card_last4": "4242",
        },
    )
    assert checkout.status_code == 201, checkout.text
    res = checkout.json()
    assert res["order"]["status"] == "paid"
    assert res["payment"]["is_simulated"] is True
    assert res["payment_status"] == "succeeded"

    # Cart cleared after checkout
    cart_after = client.get("/api/v1/cart", headers=customer_headers).json()
    assert cart_after["item_count"] == 0

    # Inventory decremented
    updated_variant = _variant_with_stock(client, "courier-10l-sling", min_stock=0)
    assert updated_variant["id"] == variant["id"]
    assert updated_variant["stock_quantity"] == initial_stock - 2

    # Order appears in history
    history = client.get("/api/v1/orders", headers=customer_headers).json()
    assert any(o["id"] == res["order"]["id"] for o in history["items"])


def test_customer_can_cancel_own_paid_order(client: TestClient, customer_headers: dict[str, str]):
    variant = _variant_with_stock(client, "merino-desk-mat")
    initial_stock = variant["stock_quantity"]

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
            "payment_outcome": "succeed",
        },
    ).json()
    order_id = checkout["order"]["id"]

    cancelled = client.post(
        f"/api/v1/orders/{order_id}/cancel",
        headers=customer_headers,
        json={"reason": "Ordered wrong size"},
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    refreshed = client.get("/api/v1/products/merino-desk-mat").json()
    v_after = next(v for v in refreshed["variants"] if v["id"] == variant["id"])
    assert v_after["stock_quantity"] == initial_stock


def test_customer_return_request_on_delivered_order(client: TestClient):
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "jordan.lee@kestrelgoods.example", "password": "CustomerPass123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    orders = client.get("/api/v1/orders?status=delivered", headers=headers).json()["items"]
    assert len(orders) >= 1

    resp = client.post(
        f"/api/v1/orders/{orders[0]['id']}/returns",
        headers=headers,
        json={"request_type": "return", "reason": "Item arrived with minor cosmetic scuff."},
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "requested"
