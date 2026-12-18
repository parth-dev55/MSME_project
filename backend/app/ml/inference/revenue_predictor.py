from datetime import datetime, timezone
from decimal import Decimal
import uuid

import joblib
import numpy as np
import pandas as pd

from app.ml.features.revenue_features import (
    REVENUE_FEATURE_COLUMNS,
    compute_causal_feature_row,
)
from app.ml.models.revenue_regressor import predict_weighted_moving_average_row
from app.ml.training.revenue_trainer import (
    get_revenue_artifact_path,
    train_and_evaluate_revenue_model,
)
from app.utils.response import scale_money

MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _next_year_month(y: int, m: int) -> tuple[int, int]:
    return (y + 1, 1) if m == 12 else (y, m + 1)


def load_or_train_revenue_artifact(
    df: pd.DataFrame,
    business_id: uuid.UUID,
    is_synthetic: bool,
    force_retrain: bool = False,
) -> dict:
    artifact_path = get_revenue_artifact_path(business_id)
    latest_month_key = str(df.iloc[-1]["month_key"]) if not df.empty else ""
    history_months = int(len(df))

    if not force_retrain and artifact_path.exists():
        loaded = joblib.load(artifact_path)
        if (
            loaded.get("history_months") == history_months
            and loaded.get("last_observed_month_key") == latest_month_key
        ):
            return loaded

    return train_and_evaluate_revenue_model(df, business_id, is_synthetic)


def predict_future_revenue_and_cashflow(
    df: pd.DataFrame,
    artifact: dict,
    horizon_months: int = 3,
) -> dict:
    pipeline = artifact["pipeline"]
    ml_history = df["revenue"].astype(float).tolist()
    baseline_history = df["revenue"].astype(float).tolist()
    expenses = df["expenses"].astype(float).tolist()

    # Estimate expected monthly expenses from trailing 3-month average outflows
    trailing_window = expenses[-3:] if len(expenses) >= 3 else expenses
    expected_expense_baseline = scale_money(float(np.mean(trailing_window)) if trailing_window else 0.0)

    cy = int(df.iloc[-1]["year"])
    cm = int(df.iloc[-1]["month"])
    next_index = len(ml_history)

    safe_horizon = max(1, min(horizon_months, 12))
    forecast_points = []
    for step in range(safe_horizon):
        cy, cm = _next_year_month(cy, cm)
        feats = compute_causal_feature_row(ml_history, next_index + step)
        x_step = pd.DataFrame([feats], columns=REVENUE_FEATURE_COLUMNS)
        pred_ml = max(0.0, float(pipeline.predict(x_step)[0]))
        pred_base = max(
            0.0,
            predict_weighted_moving_average_row(
                baseline_history[-1],
                baseline_history[-2],
                baseline_history[-3],
            ),
        )

        ml_history.append(pred_ml)
        baseline_history.append(pred_base)

        ml_dec = scale_money(pred_ml)
        base_dec = scale_money(pred_base)
        net_cash_est = scale_money(ml_dec - expected_expense_baseline)

        forecast_points.append({
            "month_key": f"{cy:04d}-{cm:02d}",
            "month_label": f"{MONTH_ABBR[cm]} {cy}",
            "predicted_revenue": ml_dec,
            "baseline_revenue": base_dec,
            "expected_expenses_estimate": expected_expense_baseline,
            "expected_net_cash_movement": net_cash_est,
            "is_forecast": True,
        })

    forecast_period = (
        f"{forecast_points[0]['month_label']} – {forecast_points[-1]['month_label']}"
        if forecast_points
        else "None"
    )
    return {
        "prediction_timestamp": datetime.now(timezone.utc),
        "forecast_period": forecast_period,
        "forecast_points": forecast_points,
    }
