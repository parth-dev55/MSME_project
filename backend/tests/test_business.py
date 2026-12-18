from fastapi.testclient import TestClient


def test_business_crud_flow(client: TestClient) -> None:
    auth = client.post(
        "/api/v1/auth/register",
        json={
            "fullName": "Vikram Rao",
            "email": "vikram@example.com",
            "password": "Password123!",
        },
    )
    headers = {"Authorization": f"Bearer {auth.json()['accessToken']}"}

    created = client.post(
        "/api/v1/businesses",
        headers=headers,
        json={
            "name": "Rao Metal Works",
            "industry": "Manufacturing",
            "businessType": "Small Enterprise",
            "currency": "INR",
            "financialYearStart": 4,
        },
    )
    assert created.status_code == 201
    biz_id = created.json()["id"]

    fetched = client.get(f"/api/v1/businesses/{biz_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Rao Metal Works"

    updated = client.patch(
        f"/api/v1/businesses/{biz_id}",
        headers=headers,
        json={"industry": "Precision Machining"},
    )
    assert updated.status_code == 200
    assert updated.json()["industry"] == "Precision Machining"
