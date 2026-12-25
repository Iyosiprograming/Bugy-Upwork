from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_register_login_refresh_logout(client: TestClient):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new.shopper@kestrelgoods.example",
            "full_name": "New Shopper",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201, reg.text
    data = reg.json()
    assert data["user"]["role"] == "customer"
    assert data["access_token"]
    assert data["refresh_token"]

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "new.shopper@kestrelgoods.example"

    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": data["refresh_token"]},
    )
    assert refreshed.status_code == 200
    new_refresh = refreshed.json()["refresh_token"]
    assert new_refresh != data["refresh_token"]

    # Old rotated token must be rejected
    reused = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": data["refresh_token"]},
    )
    assert reused.status_code == 401

    logout = client.post("/api/v1/auth/logout", json={"refresh_token": new_refresh})
    assert logout.status_code == 200

    after_logout = client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh})
    assert after_logout.status_code == 401


def test_duplicate_registration_conflict(client: TestClient):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "alex.rivera@kestrelgoods.example",
            "full_name": "Alex Duplicate",
            "password": "StrongPassword123!",
        },
    )
    assert resp.status_code == 409


def test_invalid_login_rejected(client: TestClient):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "alex.rivera@kestrelgoods.example", "password": "wrong-password"},
    )
    assert resp.status_code == 401


def test_customer_address_crud(client: TestClient, customer_headers: dict[str, str]):
    created = client.post(
        "/api/v1/users/me/addresses",
        headers=customer_headers,
        json={
            "label": "Office",
            "recipient_name": "Sam Chen",
            "line1": "900 Larimer St",
            "city": "Denver",
            "state": "CO",
            "postal_code": "80204",
            "country": "US",
        },
    )
    assert created.status_code == 201
    addr_id = created.json()["id"]

    listed = client.get("/api/v1/users/me/addresses", headers=customer_headers)
    assert listed.status_code == 200
    assert any(a["id"] == addr_id for a in listed.json())

    updated = client.patch(
        f"/api/v1/users/me/addresses/{addr_id}",
        headers=customer_headers,
        json={"label": "HQ Office", "is_default": True},
    )
    assert updated.status_code == 200
    assert updated.json()["label"] == "HQ Office"

    deleted = client.delete(f"/api/v1/users/me/addresses/{addr_id}", headers=customer_headers)
    assert deleted.status_code == 200
