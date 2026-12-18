from fastapi.testclient import TestClient

from tests.conftest import get_demo_context


def test_register_login_and_me_flow(client: TestClient) -> None:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "fullName": "Priya Nair",
            "email": "priya@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["accessToken"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "priya@example.com"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "priya@example.com", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    assert login.json()["accessToken"]


def test_enforces_business_authorization(client: TestClient) -> None:
    _, apex_id = get_demo_context(client)

    other = client.post(
        "/api/v1/auth/register",
        json={
            "fullName": "Unauthorized User",
            "email": "other@example.com",
            "password": "Password123!",
        },
    )
    other_token = other.json()["accessToken"]

    forbidden = client.get(
        f"/api/v1/businesses/{apex_id}/dashboard",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert forbidden.status_code == 403
