from decimal import Decimal
from fastapi.testclient import TestClient

from app.services.forecast_service import compute_weighted_moving_average_forecast
from tests.conftest import get_demo_context


def test_dashboard_and_analytics_consistency(client: TestClient) -> None:
    token, apex_id = get_demo_context(client)
    headers = {"Authorization": f"Bearer {token}"}

    dash = client.get(
        f"/api/v1/businesses/{apex_id}/dashboard?from=2026-07-01&to=2026-12-31",
        headers=headers,
    )
    assert dash.status_code == 200
    d = dash.json()
    assert float(d["totalRevenue"]) == 2480000.0
    assert float(d["totalExpenses"]) == 1620000.0
    assert float(d["netCashMovement"]) == 860000.0
    assert float(d["outstandingReceivables"]) == 425000.0
    assert float(d["workingCapitalProxy"]) == 1240000.0

    rev = client.get(
        f"/api/v1/businesses/{apex_id}/analytics/revenue?from=2026-07-01&to=2026-12-31",
        headers=headers,
    )
    assert rev.status_code == 200
    assert float(rev.json()["totalRevenue"]) == 2480000.0

    cf = client.get(
        f"/api/v1/businesses/{apex_id}/analytics/cash-flow?from=2026-07-01&to=2026-12-31",
        headers=headers,
    )
    assert cf.status_code == 200
    assert cf.json()["positiveCashMonths"] == 6

    wc = client.get(
        f"/api/v1/businesses/{apex_id}/analytics/working-capital",
        headers=headers,
    )
    assert wc.status_code == 200
    assert float(wc.json()["inventoryValue"]) == 815000.0
    assert float(wc.json()["operatingWorkingCapitalProxy"]) == 1240000.0
    assert wc.json()["dscr"] is None


def test_weighted_moving_average_forecast_math_and_threshold() -> None:
    insufficient = compute_weighted_moving_average_forecast(
        "INR",
        True,
        {(2026, 11): Decimal("440000"), (2026, 12): Decimal("495000")},
        3,
    )
    assert insufficient.sufficient_history is False
    assert insufficient.forecast_series == []

    # 0.5*495000 + 0.3*440000 + 0.2*430000 = 465500.00
    forecast = compute_weighted_moving_average_forecast(
        "INR",
        True,
        {
            (2026, 10): Decimal("430000"),
            (2026, 11): Decimal("440000"),
            (2026, 12): Decimal("495000"),
        },
        3,
    )
    assert forecast.sufficient_history is True
    assert forecast.forecast_series[0].predicted_revenue == Decimal("465500.00")
