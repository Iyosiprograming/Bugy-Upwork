from fastapi.testclient import TestClient


def _first_available_variant(client: TestClient, slug: str) -> dict:
    resp = client.get(f"/api/v1/products/{slug}")
    assert resp.status_code == 200
    variants = resp.json()["variants"]
    return next(v for v in variants if v["stock_quantity"] >= 5)


def test_guest_cart_add_update_remove(client: TestClient):
    variant = _first_available_variant(client, "harbor-market-tote")

    add = client.post(
        "/api/v1/cart/items",
        json={"variant_id": variant["id"], "quantity": 2},
    )
    assert add.status_code == 200
    cart = add.json()
    token = cart["guest_token"]
    assert token
    assert cart["item_count"] == 2
    assert cart["subtotal_cents"] == variant["price_cents"] * 2

    item_id = cart["items"][0]["id"]
    headers = {"X-Guest-Cart-Token": token}
    upd = client.patch(
        f"/api/v1/cart/items/{item_id}",
        headers=headers,
        json={"quantity": 3},
    )
    assert upd.status_code == 200
    assert upd.json()["item_count"] == 3

    rem = client.delete(f"/api/v1/cart/items/{item_id}", headers=headers)
    assert rem.status_code == 200
    assert rem.json()["item_count"] == 0


def test_cart_rejects_excessive_quantity(client: TestClient, customer_headers: dict[str, str]):
    product = client.get("/api/v1/products/summit-28l-pack").json()
    low_variant = next(v for v in product["variants"] if v["stock_quantity"] == 1)

    resp = client.post(
        "/api/v1/cart/items",
        headers=customer_headers,
        json={"variant_id": low_variant["id"], "quantity": 2},
    )
    assert resp.status_code == 409


def test_guest_cart_adds_new_variant_on_login(client: TestClient):
    variant = _first_available_variant(client, "alpine-32oz-flask")
    guest = client.post(
        "/api/v1/cart/items",
        json={"variant_id": variant["id"], "quantity": 2},
    ).json()

    login = client.post(
        "/api/v1/auth/login",
        headers={"X-Guest-Cart-Token": guest["guest_token"]},
        json={"email": "sam.chen@kestrelgoods.example", "password": "CustomerPass123!"},
    )
    assert login.status_code == 200
    auth_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    cart = client.get("/api/v1/cart", headers=auth_headers).json()
    assert any(i["variant_id"] == variant["id"] and i["quantity"] == 2 for i in cart["items"])


def test_coupon_apply_and_remove(client: TestClient, customer_headers: dict[str, str]):
    variant = _first_available_variant(client, "summit-28l-pack")
    client.post(
        "/api/v1/cart/items",
        headers=customer_headers,
        json={"variant_id": variant["id"], "quantity": 1},
    )

    bad = client.post("/api/v1/cart/coupon", headers=customer_headers, json={"code": "EXPIRED50"})
    assert bad.status_code == 409

    good = client.post("/api/v1/cart/coupon", headers=customer_headers, json={"code": "WELCOME10"})
    assert good.status_code == 200
    assert good.json()["coupon_valid"] is True
    assert good.json()["discount_cents"] > 0

    cleared = client.delete("/api/v1/cart/coupon", headers=customer_headers)
    assert cleared.status_code == 200
    assert cleared.json()["applied_coupon_code"] is None
