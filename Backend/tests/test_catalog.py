from fastapi.testclient import TestClient


def test_list_categories(client: TestClient):
    resp = client.get("/api/v1/categories")
    assert resp.status_code == 200
    cats = resp.json()
    assert len(cats) == 6
    assert sum(c["product_count"] for c in cats) == 54


def test_list_products_paginated(client: TestClient):
    resp = client.get("/api/v1/products?page=1&page_size=12")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 54
    assert len(data["items"]) == 12
    assert data["total_pages"] == 5


def test_filter_products_by_category_and_search(client: TestClient):
    cat_resp = client.get("/api/v1/products?category=drinkware&page_size=20")
    assert cat_resp.status_code == 200
    cat_data = cat_resp.json()
    assert cat_data["total"] == 9
    assert all(p["category_slug"] == "drinkware" for p in cat_data["items"])

    search_resp = client.get("/api/v1/products?search=keyboard")
    assert search_resp.status_code == 200
    assert any("Keyboard" in p["name"] for p in search_resp.json()["items"])


def test_get_product_detail_by_slug(client: TestClient):
    resp = client.get("/api/v1/products/summit-28l-pack")
    assert resp.status_code == 200
    product = resp.json()
    assert product["name"] == "Summit 28L Daypack"
    assert len(product["variants"]) == 3
    assert len(product["related_products"]) == 4


def test_missing_product_returns_404(client: TestClient):
    resp = client.get("/api/v1/products/does-not-exist")
    assert resp.status_code == 404
