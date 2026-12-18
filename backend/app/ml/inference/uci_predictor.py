from __future__ import annotations

from datetime import datetime
from functools import lru_cache
import json
from pathlib import Path
import sys
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.ml.evaluation.regression_metrics import evaluate_regression_predictions
from app.ml.models.revenue_regressor import BASELINE_NAME, predict_weighted_moving_average_row
from app.ml.schemas.forecast_ml import (
    MetricSnapshot,
    ModelEvaluationSummary,
    UciDatasetSummary,
    UciModelComparisonRow,
)
from app.utils.response import scale_money

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.revenue_forecasting.feature_engineering import (  # noqa: E402
    LOOKBACK_MONTHS,
    build_feature_row_from_history,
)
from ml.revenue_forecasting.preprocessing import (  # noqa: E402
    preprocess_business_monthly_dataframe,
)
from ml.revenue_forecasting.train import (  # noqa: E402
    DEFAULT_ARTIFACTS_DIR,
    train_and_evaluate_uci_pipeline,
)

MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _next_year_month(year: int, month: int) -> tuple[int, int]:
    return (year + 1, 1) if month == 12 else (year, month + 1)


def get_uci_artifacts_dir() -> Path:
    return DEFAULT_ARTIFACTS_DIR


@lru_cache(maxsize=1)
def load_uci_bundle_and_report() -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Load the persisted UCI Online Retail joblib bundle and evaluation report from disk.

    If artifacts are missing locally (while cleaned monthly data or raw dataset exists),
    train and persist them once cleanly.
    """
    artifacts_dir = get_uci_artifacts_dir()
    model_path = artifacts_dir / "revenue_forecast_model.joblib"
    report_path = artifacts_dir / "evaluation_report.json"

    if not model_path.exists() or not report_path.exists():
        train_and_evaluate_uci_pipeline(artifacts_dir=artifacts_dir, force_reprocess=False)

    bundle = joblib.load(model_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    return bundle, report


def retrain_uci_forecast_pipeline() -> tuple[dict[str, Any], dict[str, Any]]:
    """Re-run UCI chronological training & evaluation and refresh the cached joblib bundle."""
    artifacts_dir = get_uci_artifacts_dir()
    train_and_evaluate_uci_pipeline(artifacts_dir=artifacts_dir, force_reprocess=False)
    load_uci_bundle_and_report.cache_clear()
    return load_uci_bundle_and_report()


def _extract_feature_weights(model: Any, feature_columns: list[str]) -> dict[str, float]:
    if hasattr(model, "feature_importances_"):
        importances = getattr(model, "feature_importances_")
        return {
            str(col): round(float(val), 4)
            for col, val in zip(feature_columns, importances)
        }
    if hasattr(model, "named_steps") and "regressor" in model.named_steps:
        reg = model.named_steps["regressor"]
        if hasattr(reg, "coef_"):
            return {
                str(col): round(float(val), 4)
                for col, val in zip(feature_columns, reg.coef_)
            }
    return {}


def build_uci_dataset_summary_and_comparison(
    report: dict[str, Any],
) -> tuple[UciDatasetSummary, list[UciModelComparisonRow]]:
    ds = report["dataset"]
    splits = report["splits"]
    sel = report["selection"]
    prod = report.get("production_readiness", {})

    excluded_labels = [
        f"{item.get('month_key')} ({item.get('active_days')} active days)"
        for item in ds.get("excluded_partial_months", [])
    ]

    dataset_summary = UciDatasetSummary(
        dataset_name=str(ds["name"]),
        source_url=str(ds["source_url"]),
        currency="GBP",
        raw_rows=int(ds["raw_rows"]),
        clean_rows=int(ds["clean_rows"]),
        complete_months=int(ds["complete_months"]),
        supervised_rows=int(ds["supervised_rows"]),
        complete_month_range=str(ds["complete_month_range"]),
        train_months=[str(m) for m in splits["train_months"]],
        validation_months=[str(m) for m in splits["validation_months"]],
        test_months=[str(m) for m in splits["test_months"]],
        excluded_partial_months=excluded_labels,
        is_production_ready=bool(prod.get("is_production_ready", False)),
        selection_criterion=str(sel["criterion"]),
    )

    selected_key = str(sel["selected_model_key"])
    comparison_rows: list[UciModelComparisonRow] = []
    for item in report.get("model_comparison", []):
        comparison_rows.append(
            UciModelComparisonRow(
                model_key=str(item["model_key"]),
                model_name=str(item["model_name"]),
                is_baseline=bool(item["is_baseline"]),
                is_selected=(str(item["model_key"]) == selected_key),
                validation_metrics=MetricSnapshot(**item["validation_metrics"]),
                test_metrics=MetricSnapshot(**item["test_metrics"]),
                walk_forward_metrics=MetricSnapshot(**item["walk_forward_metrics"]),
                beats_baseline_on_val=bool(item.get("beats_baseline_on_val", False)),
                beats_baseline_on_test=bool(item.get("beats_baseline_on_test", False)),
                beats_baseline_on_walk_forward=bool(item.get("beats_baseline_on_walk_forward", False)),
            )
        )

    return dataset_summary, comparison_rows


def preprocess_business_series(df: pd.DataFrame) -> pd.DataFrame:
    """Apply the identical preprocessing module used for UCI dataset preparation."""
    return preprocess_business_monthly_dataframe(df)


def evaluate_business_backtest_with_uci_model(
    df: pd.DataFrame,
    bundle: dict[str, Any],
    report: dict[str, Any],
    business_currency: str,
    is_synthetic: bool,
) -> tuple[list[float | None], ModelEvaluationSummary]:
    """
    Run strictly causal 1-step-ahead backtest over the business's historical months (t >= 3)
    using the saved UCI model, without retraining or leaking future months.
    """
    model = bundle["model"]
    feature_columns: list[str] = list(bundle["feature_columns"])
    revs = df["revenue"].astype(float).tolist()
    months = df["month"].astype(int).tolist()

    backtest_preds: list[float | None] = [None] * len(revs)
    actual_eval: list[float] = []
    model_eval: list[float] = []
    baseline_eval: list[float] = []

    for idx in range(LOOKBACK_MONTHS, len(revs)):
        history = revs[:idx]
        feats = build_feature_row_from_history(history, target_month_number=months[idx])
        x_row = np.asarray([[feats[col] for col in feature_columns]], dtype=float)
        pred_ratio = float(np.clip(model.predict(x_row)[0], 0.2, 3.0))
        pred_ml = max(0.0, pred_ratio * float(feats["anchor_rolling_mean_3"]))
        pred_base = max(
            0.0,
            predict_weighted_moving_average_row(history[-1], history[-2], history[-3]),
        )

        backtest_preds[idx] = pred_ml
        actual_eval.append(float(revs[idx]))
        model_eval.append(pred_ml)
        baseline_eval.append(pred_base)

    model_metrics = evaluate_regression_predictions(np.asarray(actual_eval), np.asarray(model_eval))
    baseline_metrics = evaluate_regression_predictions(np.asarray(actual_eval), np.asarray(baseline_eval))

    sel = report["selection"]
    summary = ModelEvaluationSummary(
        model_name=str(bundle["selected_model_name"]),
        model_version=str(bundle["model_version"]),
        baseline_name=BASELINE_NAME,
        trained_at=datetime.fromisoformat(str(bundle["trained_at"])),
        training_period=f"UCI Online Retail ({bundle['training_period']})",
        validation_period=(
            f"Business Causal Backtest ({df.iloc[LOOKBACK_MONTHS]['month_label']} – "
            f"{df.iloc[-1]['month_label']})"
        ),
        train_samples=int(report["dataset"]["supervised_rows"]),
        test_samples=int(len(actual_eval)),
        model_mae=float(model_metrics["mae"]),
        model_rmse=float(model_metrics["rmse"]),
        model_mape_percent=model_metrics["mape_percent"],
        baseline_mae=float(baseline_metrics["mae"]),
        baseline_rmse=float(baseline_metrics["rmse"]),
        baseline_mape_percent=baseline_metrics["mape_percent"],
        beats_baseline=bool(model_metrics["rmse"] <= baseline_metrics["rmse"]),
        is_synthetic_data=is_synthetic,
        evaluation_currency=business_currency,
        uci_walk_forward_rmse=float(sel["selected_model_walk_forward_metrics"]["rmse"]),
        uci_test_rmse=float(sel["selected_model_test_metrics"]["rmse"]),
        uci_test_mape_percent=sel["selected_model_test_metrics"]["mape_percent"],
        is_production_ready=bool(report.get("production_readiness", {}).get("is_production_ready", False)),
        feature_weights=_extract_feature_weights(model, feature_columns),
    )
    return backtest_preds, summary


def predict_future_with_uci_model(
    df: pd.DataFrame,
    bundle: dict[str, Any],
    horizon_months: int = 3,
) -> list[dict[str, Any]]:
    """
    Generate recursive multi-step revenue and net cash-flow forecasts using the saved UCI joblib model
    and strictly identical causal feature engineering.
    """
    model = bundle["model"]
    feature_columns: list[str] = list(bundle["feature_columns"])
    ml_history = df["revenue"].astype(float).tolist()
    baseline_history = df["revenue"].astype(float).tolist()
    expenses = df["expenses"].astype(float).tolist()

    trailing_window = expenses[-3:] if len(expenses) >= 3 else expenses
    expected_expense_baseline = scale_money(float(np.mean(trailing_window)) if trailing_window else 0.0)

    cy = int(df.iloc[-1]["year"])
    cm = int(df.iloc[-1]["month"])
    safe_horizon = max(1, min(horizon_months, 12))

    forecast_points: list[dict[str, Any]] = []
    for _ in range(safe_horizon):
        cy, cm = _next_year_month(cy, cm)
        feats = build_feature_row_from_history(ml_history, target_month_number=cm)
        x_step = np.asarray([[feats[col] for col in feature_columns]], dtype=float)
        pred_ratio = float(np.clip(model.predict(x_step)[0], 0.2, 3.0))
        pred_ml = max(0.0, pred_ratio * float(feats["anchor_rolling_mean_3"]))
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

        forecast_points.append(
            {
                "month_key": f"{cy:04d}-{cm:02d}",
                "month_label": f"{MONTH_ABBR[cm]} {cy}",
                "predicted_revenue": ml_dec,
                "baseline_revenue": base_dec,
                "expected_expenses_estimate": expected_expense_baseline,
                "expected_net_cash_movement": net_cash_est,
                "is_forecast": True,
            }
        )

    return forecast_points
