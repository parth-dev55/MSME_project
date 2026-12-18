from __future__ import annotations

import math
from typing import Any, Callable

import numpy as np
import pandas as pd

from ml.revenue_forecasting.feature_engineering import CAUSAL_FEATURE_COLUMNS


def compute_regression_metrics(
    y_true: np.ndarray | list[float],
    y_pred: np.ndarray | list[float],
) -> dict[str, float | None]:
    """
    Compute standard forecasting metrics in real currency units (not normalized ratios).

    Returns MAE, RMSE, and MAPE (% when all targets are non-zero).
    """
    actual = np.asarray(y_true, dtype=float)
    predicted = np.asarray(y_pred, dtype=float)
    if len(actual) == 0:
        return {"mae": None, "rmse": None, "mape_percent": None, "sample_count": 0}

    errors = actual - predicted
    mae = float(np.mean(np.abs(errors)))
    rmse = float(math.sqrt(np.mean(np.square(errors))))

    non_zero = np.abs(actual) > 1e-6
    mape_percent: float | None = None
    if np.any(non_zero):
        mape_percent = float(np.mean(np.abs(errors[non_zero] / actual[non_zero])) * 100.0)

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "mape_percent": round(mape_percent, 2) if mape_percent is not None else None,
        "sample_count": int(len(actual)),
    }


def predict_weighted_moving_average(rows: pd.DataFrame) -> np.ndarray:
    """
    Predict revenue using MSME Pulse's documented 3-month weighted moving average baseline:
    Forecast_t = 0.5 * lag_1 + 0.3 * lag_2 + 0.2 * lag_3.
    """
    return (
        0.5 * rows["revenue_lag_1"].to_numpy(dtype=float)
        + 0.3 * rows["revenue_lag_2"].to_numpy(dtype=float)
        + 0.2 * rows["revenue_lag_3"].to_numpy(dtype=float)
    )


def predict_simple_moving_average(rows: pd.DataFrame) -> np.ndarray:
    """Predict revenue using the unweighted 3-month rolling mean anchor."""
    return rows["anchor_rolling_mean_3"].to_numpy(dtype=float)


def chronological_train_val_test_split(
    supervised_df: pd.DataFrame,
    train_size: int = 5,
    val_size: int = 2,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split supervised time-series rows strictly chronologically without shuffling.
    """
    ordered = supervised_df.sort_values(["year", "month"]).reset_index(drop=True)
    total = len(ordered)
    if total < train_size + val_size + 1:
        raise ValueError(
            f"Not enough supervised rows ({total}) for train={train_size}, val={val_size}, test>=1."
        )

    train_df = ordered.iloc[:train_size].copy()
    val_df = ordered.iloc[train_size : train_size + val_size].copy()
    test_df = ordered.iloc[train_size + val_size :].copy()
    return train_df, val_df, test_df


def run_expanding_walk_forward_validation(
    supervised_df: pd.DataFrame,
    model_factory: Callable[[], Any],
    feature_columns: list[str] | None = None,
    min_train_size: int = 5,
) -> dict[str, Any]:
    """
    Evaluate a ratio-target regressor using expanding-window 1-step-ahead walk-forward validation.

    At each step k >= min_train_size:
      - Fits ONLY on supervised_df[0 : k]
      - Predicts supervised_df[k] strictly out-of-sample
      - Reconstructs revenue = predicted_ratio * causal_rolling_mean_3
    """
    cols = feature_columns or CAUSAL_FEATURE_COLUMNS
    ordered = supervised_df.sort_values(["year", "month"]).reset_index(drop=True)
    if len(ordered) <= min_train_size:
        return {
            "steps": [],
            "metrics": compute_regression_metrics([], []),
        }

    actuals: list[float] = []
    preds: list[float] = []
    steps: list[dict[str, Any]] = []

    for split_idx in range(min_train_size, len(ordered)):
        train_slice = ordered.iloc[:split_idx]
        test_row = ordered.iloc[[split_idx]]

        x_train = train_slice[cols].to_numpy(dtype=float)
        y_train = train_slice["target_ratio"].to_numpy(dtype=float)
        x_next = test_row[cols].to_numpy(dtype=float)

        estimator = model_factory()
        estimator.fit(x_train, y_train)
        pred_ratio = float(np.clip(estimator.predict(x_next)[0], 0.2, 3.0))
        anchor = float(test_row["anchor_rolling_mean_3"].iloc[0])
        pred_revenue = max(0.0, pred_ratio * anchor)
        actual_revenue = float(test_row["target_revenue"].iloc[0])

        actuals.append(actual_revenue)
        preds.append(pred_revenue)
        steps.append(
            {
                "month_key": str(test_row["month_key"].iloc[0]),
                "train_end_month": str(train_slice["month_key"].iloc[-1]),
                "train_rows": int(len(train_slice)),
                "actual_revenue": round(actual_revenue, 2),
                "predicted_revenue": round(pred_revenue, 2),
                "abs_error": round(abs(actual_revenue - pred_revenue), 2),
            }
        )

    return {
        "steps": steps,
        "metrics": compute_regression_metrics(actuals, preds),
    }


def run_baseline_walk_forward(
    supervised_df: pd.DataFrame,
    predictor_fn: Callable[[pd.DataFrame], np.ndarray],
    min_train_size: int = 5,
) -> dict[str, Any]:
    """Run expanding walk-forward evaluation for stateless moving-average baselines."""
    ordered = supervised_df.sort_values(["year", "month"]).reset_index(drop=True)
    if len(ordered) <= min_train_size:
        return {"steps": [], "metrics": compute_regression_metrics([], [])}

    eval_rows = ordered.iloc[min_train_size:].copy()
    preds = predictor_fn(eval_rows)
    actuals = eval_rows["target_revenue"].to_numpy(dtype=float)

    steps = []
    for idx, (_, row) in enumerate(eval_rows.iterrows()):
        pred_val = float(preds[idx])
        act_val = float(row["target_revenue"])
        steps.append(
            {
                "month_key": str(row["month_key"]),
                "train_end_month": str(ordered.iloc[min_train_size + idx - 1]["month_key"]),
                "train_rows": int(min_train_size + idx),
                "actual_revenue": round(act_val, 2),
                "predicted_revenue": round(pred_val, 2),
                "abs_error": round(abs(act_val - pred_val), 2),
            }
        )

    return {
        "steps": steps,
        "metrics": compute_regression_metrics(actuals, preds),
    }
