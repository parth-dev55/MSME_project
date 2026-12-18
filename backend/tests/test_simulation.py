from fastapi.testclient import TestClient

from tests.conftest import get_demo_context


def test_simulation_does_not_mutate_baseline_records(client: TestClient) -> None:
    token, apex_id = get_demo_context(client)
    headers = {"Authorization": f"Bearer {token}"}

    sim = client.post(
        f"/api/v1/businesses/{apex_id}/scenarios?from=2026-07-01&to=2026-12-31",
        headers=headers,
        json={
            "revenueChangePercent": 10,
            "expenseChangePercent": -5,
            "collectionImprovementPercent": 40,
            "inventoryChangePercent": 0,
        },
    )
    assert sim.status_code == 201
    data = sim.json()
    assert data["isSimulated"] is True
    assert float(data["baseline"]["revenue"]) == 2480000.0
    assert float(data["scenario"]["revenue"]) == 2728000.0
    assert float(data["scenario"]["outstandingReceivables"]) == 255000.0

    # Verify persisted baseline dashboard remains unaltered
    dash = client.get(
        f"/api/v1/businesses/{apex_id}/dashboard?from=2026-07-01&to=2026-12-31",
        headers=headers,
    )
    assert float(dash.json()["totalRevenue"]) == 2480000.0
    assert float(dash.json()["outstandingReceivables"]) == 425000.0

    # Recommendations & Report endpoints also succeed deterministically without Gemini key
    recs = client.get(f"/api/v1/businesses/{apex_id}/recommendations", headers=headers)
    assert recs.status_code == 200
    assert len(recs.json()["items"]) >= 1

    rep = client.get(f"/api/v1/businesses/{apex_id}/reports/financial-health", headers=headers)
    assert rep.status_code == 200
    assert rep.json()["businessName"] == "Apex Precision Components"
