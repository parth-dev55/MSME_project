from pathlib import Path

from fastapi.testclient import TestClient

DATASETS_DIR = Path(__file__).resolve().parents[2] / "datasets"


def test_end_to_end_prototype_workflow_from_sample_csv_datasets(client: TestClient) -> None:
    """
    Verify the complete MSME Pulse prototype pipeline from blank registration & CSV ingestion
    through deterministic financial analytics, credit readiness, early warnings, UCI ML revenue
    forecasting, what-if simulation, recommendations, and financial report generation.
    """
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "fullName": "Anita Kulkarni",
            "email": "anita.e2e@deccanprecision.in",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["accessToken"]
    headers = {"Authorization": f"Bearer {token}"}

    biz_resp = client.post(
        "/api/v1/businesses",
        headers=headers,
        json={
            "name": "Deccan Precision Engineering",
            "industry": "Precision Engineering",
            "businessType": "Manufacturing MSME",
            "currency": "INR",
            "financialYearStart": 4,
        },
    )
    assert biz_resp.status_code == 201
    biz_id = biz_resp.json()["id"]

    # 1. Clean 12-month sample transactions CSV -> 24 valid rows ingested
    tx_bytes = (DATASETS_DIR / "sample" / "sample_transactions_12m.csv").read_bytes()
    tx_import = client.post(
        f"/api/v1/businesses/{biz_id}/imports/transactions",
        headers=headers,
        files={"file": ("sample_transactions_12m.csv", tx_bytes, "text/csv")},
    )
    assert tx_import.status_code == 200
    tx_body = tx_import.json()
    assert tx_body["status"] == "COMPLETED"
    assert tx_body["totalRows"] == 24
    assert tx_body["validRows"] == 24
    assert tx_body["errorRows"] == 0

    # 2. Sample invoices CSV (paid + pending + partially paid + overdue) -> 8 valid rows
    inv_bytes = (DATASETS_DIR / "sample" / "sample_invoices.csv").read_bytes()
    inv_import = client.post(
        f"/api/v1/businesses/{biz_id}/imports/invoices",
        headers=headers,
        files={"file": ("sample_invoices.csv", inv_bytes, "text/csv")},
    )
    assert inv_import.status_code == 200
    assert inv_import.json()["validRows"] == 8
    assert inv_import.json()["errorRows"] == 0

    # 3. Sample inventory snapshot CSV -> 6 SKUs
    stk_bytes = (DATASETS_DIR / "sample" / "sample_inventory.csv").read_bytes()
    stk_import = client.post(
        f"/api/v1/businesses/{biz_id}/imports/inventory",
        headers=headers,
        files={"file": ("sample_inventory.csv", stk_bytes, "text/csv")},
    )
    assert stk_import.status_code == 200
    assert stk_import.json()["validRows"] == 6
    assert stk_import.json()["errorRows"] == 0

    # 4. Edge-case validation CSV -> 5 valid rows committed, 3 invalid rows quarantined & retrievable
    edge_bytes = (DATASETS_DIR / "synthetic" / "synthetic_validation_edge_cases.csv").read_bytes()
    edge_import = client.post(
        f"/api/v1/businesses/{biz_id}/imports/transactions",
        headers=headers,
        files={"file": ("synthetic_validation_edge_cases.csv", edge_bytes, "text/csv")},
    )
    assert edge_import.status_code == 200
    edge_body = edge_import.json()
    assert edge_body["status"] == "COMPLETED_WITH_WARNINGS"
    assert edge_body["totalRows"] == 8
    assert edge_body["validRows"] == 5
    assert edge_body["errorRows"] == 3

    err_resp = client.get(f"/api/v1/imports/{edge_body['importId']}/errors", headers=headers)
    assert err_resp.status_code == 200
    assert len(err_resp.json()) == 3

    # 5. Investigation outputs: Dashboard, Analytics, Working Capital (DSCR = NOT_AVAILABLE / null)
    dash = client.get(f"/api/v1/businesses/{biz_id}/dashboard?from=2026-01-01&to=2026-12-31", headers=headers)
    assert dash.status_code == 200
    assert float(dash.json()["totalRevenue"]) > 0
    assert float(dash.json()["outstandingReceivables"]) > 0

    wc = client.get(f"/api/v1/businesses/{biz_id}/analytics/working-capital?asOf=2026-12-31", headers=headers)
    assert wc.status_code == 200
    assert wc.json()["dscr"] is None
    assert float(wc.json()["inventoryValue"]) > 0

    # 6. Credit readiness assessment & early-warning alerts
    assess = client.post(f"/api/v1/businesses/{biz_id}/assessments?from=2026-01-01&to=2026-12-31", headers=headers)
    assert assess.status_code == 201
    assess_body = assess.json()
    dscr_factor = next(f for f in assess_body["factors"] if f["name"] == "DEBT_SERVICING")
    assert dscr_factor["status"] == "NOT_AVAILABLE"
    assert dscr_factor["score"] is None
    assert assess_body["assessmentType"] == "INDICATIVE_READINESS"

    alerts = client.get(f"/api/v1/businesses/{biz_id}/alerts?from=2026-01-01&to=2026-12-31", headers=headers)
    assert alerts.status_code == 200
    assert len(alerts.json()) >= 1

    # 7. Saved UCI ML Revenue Forecast (12 months available -> SUFFICIENT_FOR_ML)
    forecast = client.get(f"/api/v1/businesses/{biz_id}/forecast/revenue?horizonMonths=3", headers=headers)
    assert forecast.status_code == 200
    f_body = forecast.json()
    assert f_body["mlModelUsed"] is True
    assert f_body["dataSufficiencyStatus"] == "SUFFICIENT_FOR_ML"
    assert f_body["datasetSummary"]["isProductionReady"] is False
    assert len(f_body["forecastSeries"]) == 3

    # 8. Non-destructive What-If Simulation & Verified-Metric Recommendations & Report Download
    sim = client.post(
        f"/api/v1/businesses/{biz_id}/scenarios?from=2026-01-01&to=2026-12-31",
        headers=headers,
        json={
            "revenueChangePercent": 10,
            "expenseChangePercent": -5,
            "collectionImprovementPercent": 30,
            "inventoryChangePercent": 0,
        },
    )
    assert sim.status_code == 201
    sim_body = sim.json()
    assert sim_body["isSimulated"] is True
    assert float(sim_body["scenario"]["netCashMovement"]) > float(sim_body["baseline"]["netCashMovement"])

    rec = client.get(f"/api/v1/businesses/{biz_id}/recommendations?from=2026-01-01&to=2026-12-31", headers=headers)
    assert rec.status_code == 200
    assert len(rec.json()["items"]) >= 1

    report_dl = client.get(
        f"/api/v1/businesses/{biz_id}/reports/financial-health/download?from=2026-01-01&to=2026-12-31",
        headers=headers,
    )
    assert report_dl.status_code == 200
