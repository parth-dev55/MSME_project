from datetime import date, datetime
from decimal import Decimal
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient
import numpy as np
import pandas as pd

from app.ml.inference.uci_predictor import (
    evaluate_business_backtest_with_uci_model,
    get_uci_artifacts_dir,
    load_uci_bundle_and_report,
    predict_future_with_uci_model,
)
from app.ml.services.ml_forecast_service import MlForecastService
from app.models.business import Business
from app.models.transaction import Transaction
from tests.conftest import get_demo_context

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.revenue_forecasting.feature_engineering import (  # noqa: E402
    build_feature_row_from_history,
    create_supervised_revenue_features,
)
from ml.revenue_forecasting.preprocessing import (  # noqa: E402
    aggregate_uci_monthly_revenue,
    clean_online_retail_transactions,
    preprocess_business_monthly_dataframe,
)


def _sample_12m_df() -> pd.DataFrame:
    revs = [
        310000, 325000, 360000, 355000, 380000, 410000,
        350000, 370000, 395000, 430000, 440000, 495000,
    ]
    exps = [
        230000, 240000, 255000, 255000, 265000, 275000,
        240000, 252000, 268000, 278000, 285000, 297000,
    ]
    abbrs = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    rows = [
        {
            "year": 2026,
            "month": m,
            "month_key": f"2026-{m:02d}",
            "month_label": f"{abbrs[m]} 2026",
            "revenue": float(revs[m - 1]),
            "expenses": float(exps[m - 1]),
        }
        for m in range(1, 13)
    ]
    return preprocess_business_monthly_dataframe(pd.DataFrame(rows))


def test_uci_preprocessing_cleaning_and_partial_month_exclusion() -> None:
    # Synthetic mini ledger mirroring UCI anomalies: exact dup, cancellation 'C', zero price, partial trailing month
    rows = []
    for day in range(1, 20):
        rows.append({
            "InvoiceNo": f"500{day}",
            "StockCode": "SKU1",
            "Description": "Item A",
            "Quantity": 10,
            "InvoiceDate": datetime(2024, 1, day, 10, 0),
            "UnitPrice": 5.0,
            "CustomerID": 1001.0,
            "Country": "United Kingdom",
        })
    # Exact duplicate of first row -> dropped
    rows.append(dict(rows[0]))
    # Cancellation invoice -> excluded
    rows.append({
        "InvoiceNo": "C5001",
        "StockCode": "SKU1",
        "Description": "Item A",
        "Quantity": -5,
        "InvoiceDate": datetime(2024, 1, 5, 11, 0),
        "UnitPrice": 5.0,
        "CustomerID": 1001.0,
        "Country": "United Kingdom",
    })
    # Zero unit price -> excluded
    rows.append({
        "InvoiceNo": "5099",
        "StockCode": "SKU2",
        "Description": None,
        "Quantity": 3,
        "InvoiceDate": datetime(2024, 1, 8, 12, 0),
        "UnitPrice": 0.0,
        "CustomerID": None,
        "Country": "United Kingdom",
    })
    # Partial trailing Feb month with only 2 active days ending Feb 3 -> excluded
    for day in [1, 3]:
        rows.append({
            "InvoiceNo": f"520{day}",
            "StockCode": "SKU1",
            "Description": "Item A",
            "Quantity": 2,
            "InvoiceDate": datetime(2024, 2, day, 9, 0),
            "UnitPrice": 5.0,
            "CustomerID": None,
            "Country": "United Kingdom",
        })

    raw_df = pd.DataFrame(rows)
    cleaned, report = clean_online_retail_transactions(raw_df)
    assert report["cleaning_summary"]["exact_duplicates_detected"] == 1
    assert report["cleaning_summary"]["cancellation_rows_excluded_after_dedup"] == 1
    assert report["cleaning_summary"]["non_positive_unit_price_rows_after_dedup"] == 1
    assert len(cleaned) == 21  # 19 Jan + 2 Feb clean rows

    monthly, excluded = aggregate_uci_monthly_revenue(cleaned)
    assert len(monthly) == 1
    assert monthly.loc[0, "month_key"] == "2024-01"
    assert float(monthly.loc[0, "revenue"]) == 19 * 10 * 5.0
    assert len(excluded) == 1
    assert excluded[0]["month_key"] == "2024-02"


def test_causal_feature_engineering_has_zero_leakage() -> None:
    df = _sample_12m_df()
    sup = create_supervised_revenue_features(df)

    # 12 months with 3-month causal lookback -> 9 supervised points starting Apr 2026
    assert len(sup) == 9
    assert sup.loc[0, "month_label"] == "Apr 2026"
    assert sup.loc[0, "target_revenue"] == 355000.0
    assert sup.loc[0, "revenue_lag_1"] == 360000.0
    assert sup.loc[0, "revenue_lag_2"] == 325000.0
    assert sup.loc[0, "revenue_lag_3"] == 310000.0
    expected_anchor = float(np.mean([360000.0, 325000.0, 310000.0]))
    assert np.isclose(sup.loc[0, "anchor_rolling_mean_3"], expected_anchor)
    assert np.isclose(sup.loc[0, "lag_1_ratio"], 360000.0 / expected_anchor)

    # Changing future target must NEVER alter features at step 0
    mutated = df.copy()
    mutated.loc[3:, "revenue"] = 99999999.0
    sup_mut = create_supervised_revenue_features(mutated)
    for col in ["lag_1_ratio", "lag_2_ratio", "rolling_cv_3", "mom_growth_1m", "growth_2m", "month_sin", "month_cos"]:
        assert np.isclose(sup.loc[0, col], sup_mut.loc[0, col])

    # Single-step feature helper validates >= 3 prior months requirement
    step_feats = build_feature_row_from_history([310000.0, 325000.0, 360000.0], target_month_number=4)
    assert np.isclose(step_feats["anchor_rolling_mean_3"], expected_anchor)


def test_uci_saved_joblib_artifacts_and_scale_inference() -> None:
    artifacts_dir = get_uci_artifacts_dir()
    for fname in [
        "revenue_forecast_model.joblib",
        "preprocessing_config.json",
        "feature_list.json",
        "evaluation_report.json",
        "model_metadata.json",
    ]:
        assert (artifacts_dir / fname).exists(), f"Missing UCI ML artifact: {fname}"

    eval_report = json.loads((artifacts_dir / "evaluation_report.json").read_text(encoding="utf-8"))
    assert eval_report["dataset"]["complete_months"] == 12
    assert eval_report["production_readiness"]["is_production_ready"] is False
    assert len(eval_report["model_comparison"]) == 4

    bundle, report = load_uci_bundle_and_report()
    df = _sample_12m_df()

    backtest_preds, summary = evaluate_business_backtest_with_uci_model(
        df=df,
        bundle=bundle,
        report=report,
        business_currency="INR",
        is_synthetic=True,
    )
    assert backtest_preds[:3] == [None, None, None]
    assert all(p is not None and p > 0 for p in backtest_preds[3:])
    assert summary.model_version == bundle["model_version"]
    assert summary.is_production_ready is False
    assert summary.test_samples == 9

    forecast_pts = predict_future_with_uci_model(df, bundle, horizon_months=3)
    assert len(forecast_pts) == 3
    assert forecast_pts[0]["month_label"] == "Jan 2027"
    assert forecast_pts[0]["predicted_revenue"] > Decimal("0")
    assert forecast_pts[0]["expected_expenses_estimate"] > Decimal("0")


def test_insufficient_history_handles_gracefully(db_session) -> None:
    biz = Business(
        name="Short History Co",
        industry="Retail",
        business_type="Micro",
        currency="INR",
        financial_year_start=4,
        is_demo=False,
    )
    db_session.add(biz)
    db_session.flush()

    for m, amt in [(11, 100000), (12, 120000)]:
        db_session.add(Transaction(
            business_id=biz.id,
            transaction_date=date(2026, m, 10),
            description="Sale",
            amount=Decimal(amt),
            direction="IN",
            category="CUSTOMER_RECEIPT",
            deduplication_key=f"k-{m}",
            is_synthetic=False,
        ))
    db_session.commit()

    resp = MlForecastService(db_session).get_forecast(biz, horizon_months=3)
    assert resp.ml_model_used is False
    assert resp.data_sufficiency_status == "INSUFFICIENT_HISTORY"
    assert resp.sufficient_history is False

    for m, amt in [(9, 90000), (10, 95000)]:
        db_session.add(Transaction(
            business_id=biz.id,
            transaction_date=date(2026, m, 10),
            description="Sale",
            amount=Decimal(amt),
            direction="IN",
            category="CUSTOMER_RECEIPT",
            deduplication_key=f"k-{m}",
            is_synthetic=False,
        ))
    db_session.commit()

    resp4 = MlForecastService(db_session).get_forecast(biz, horizon_months=3)
    assert resp4.ml_model_used is False
    assert resp4.data_sufficiency_status == "BASELINE_FALLBACK_ONLY"
    assert resp4.sufficient_history is True
    assert len(resp4.forecast_series) == 3


def test_ml_forecast_and_evaluation_api_endpoints(client: TestClient) -> None:
    token, apex_id = get_demo_context(client)
    headers = {"Authorization": f"Bearer {token}"}

    forecast_resp = client.get(
        f"/api/v1/businesses/{apex_id}/forecast/revenue?horizonMonths=3",
        headers=headers,
    )
    assert forecast_resp.status_code == 200
    body = forecast_resp.json()
    assert body["mlModelUsed"] is True
    assert body["method"] == "UCI_ONLINE_RETAIL_ML_FORECAST"
    assert body["modelName"] == "XGBoost Regressor"
    assert body["modelVersion"].startswith("uci-retail-")
    assert body["dataSufficiencyStatus"] == "SUFFICIENT_FOR_ML"
    assert body["datasetSummary"]["completeMonths"] == 12
    assert body["datasetSummary"]["isProductionReady"] is False
    assert len(body["modelComparison"]) == 4
    assert len(body["historicalSeries"]) == 12
    assert body["historicalSeries"][0]["predictedBacktestRevenue"] is None
    assert body["historicalSeries"][3]["predictedBacktestRevenue"] is not None
    assert len(body["forecastSeries"]) == 3
    assert body["forecastSeries"][0]["expectedNetCashMovement"] is not None

    retrain_resp = client.post(
        f"/api/v1/businesses/{apex_id}/ml/forecast/train?horizonMonths=4",
        headers=headers,
    )
    assert retrain_resp.status_code == 200
    assert len(retrain_resp.json()["forecastSeries"]) == 4

    eval_resp = client.get(
        f"/api/v1/businesses/{apex_id}/ml/evaluation",
        headers=headers,
    )
    assert eval_resp.status_code == 200
    assert len(eval_resp.json()["models"]) == 1
    assert len(eval_resp.json()["uciModelComparison"]) == 4

    # Unauthorized user gets 403
    other = client.post(
        "/api/v1/auth/register",
        json={"fullName": "Other", "email": "mlother@example.com", "password": "Password123!"},
    )
    forbidden = client.get(
        f"/api/v1/businesses/{apex_id}/ml/evaluation",
        headers={"Authorization": f"Bearer {other.json()['accessToken']}"},
    )
    assert forbidden.status_code == 403
