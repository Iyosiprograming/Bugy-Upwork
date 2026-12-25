from fastapi.testclient import TestClient


def test_admin_routes_block_customers(client: TestClient, customer_headers: dict[str, str]):
    assert client.get("/api/v1/admin/stats").status_code == 401
    assert client.get("/api/v1/admin/stats", headers=customer_headers).status_code == 403
    assert client.get("/api/v1/admin/customers", headers=customer_headers).status_code == 403


def test_admin_dashboard_stats(client: TestClient, admin_headers: dict[str, str]):
    resp = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert resp.status_code == 200
    stats = resp.json()
    assert stats["active_products_count"] == 54
    assert stats["total_orders_count"] >= 10
    assert stats["total_revenue_cents"] > 0


def test_admin_create_product_and_adjust_inventory(client: TestClient, admin_headers: dict[str, str]):
    cats = client.get("/api/v1/admin/categories", headers=admin_headers).json()
    cat_id = cats[0]["id"]

    created = client.post(
        "/api/v1/admin/products",
        headers=admin_headers,
        json={
            "category_id": cat_id,
            "name": "Test Utility Sling",
            "slug": "test-utility-sling",
            "short_description": "Compact sling created during admin verification.",
            "base_price_cents": 6500,
            "variants": [
                {
                    "sku": "KST-TEST-SLING-01",
                    "title": "Black",
                    "color": "Black",
                    "color_hex": "#111111",
                    "price_cents": 6500,
                    "stock_quantity": 10,
                }
            ],
        },
    )
    assert created.status_code == 201, created.text
    variant_id = created.json()["variants"][0]["id"]

    adj = client.post(
        f"/api/v1/admin/inventory/{variant_id}/adjust",
        headers=admin_headers,
        json={"delta": 5, "reason": "restock_delivery", "note": "Shipment #42"},
    )
    assert adj.status_code == 200
    assert adj.json()["stock_quantity"] == 15

    movements = client.get(
        f"/api/v1/admin/inventory/movements?variant_id={variant_id}",
        headers=admin_headers,
    ).json()
    assert len(movements) >= 2


def test_admin_invalid_order_transition_rejected(client: TestClient, admin_headers: dict[str, str]):
    orders = client.get("/api/v1/admin/orders?status=refunded", headers=admin_headers).json()["items"]
    assert len(orders) >= 1
    bad = client.patch(
        f"/api/v1/admin/orders/{orders[0]['id']}/status",
        headers=admin_headers,
        json={"status": "paid"},
    )
    assert bad.status_code == 409


def test_admin_coupon_create_and_list(client: TestClient, admin_headers: dict[str, str]):
    created = client.post(
        "/api/v1/admin/coupons",
        headers=admin_headers,
        json={
            "code": "WINTER15",
            "description": "15% off winter promo",
            "discount_type": "percentage",
            "discount_value": 15,
            "min_order_cents": 5000,
            "max_uses": 50,
            "max_uses_per_user": 1,
        },
    )
    assert created.status_code == 201
    listed = client.get("/api/v1/admin/coupons", headers=admin_headers).json()
    assert any(c["code"] == "WINTER15" for c in listed)
