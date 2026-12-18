from __future__ import annotations

import math
from typing import Iterable

import numpy as np
import pandas as pd

CAUSAL_FEATURE_COLUMNS: list[str] = [
    "lag_1_ratio",
    "lag_2_ratio",
    "lag_3_ratio",
    "rolling_cv_3",
    "mom_growth_1m",
    "growth_2m",
    "trend_slope_3m",
    "month_sin",
    "month_cos",
]

LOOKBACK_MONTHS = 3
EPSILON = 1e-6


def _safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator is None or abs(float(denominator)) < EPSILON:
        return default
    return float(numerator) / float(denominator)


def build_feature_row_from_history(
    history_revenues: Iterable[float],
    target_month_number: int,
) -> dict[str, float]:
    """
    Build strictly causal features for predicting one step ahead using ONLY historical revenue up to t-1.

    Parameters:
        history_revenues: Ordered revenue observations `[y_0, ..., y_{t-1}]` (must contain at least 3 months).
        target_month_number: Calendar month (1..12) of the target month `t` being predicted.
    """
    values = [max(0.0, float(v)) for v in history_revenues]
    if len(values) < LOOKBACK_MONTHS:
        raise ValueError(
            f"At least {LOOKBACK_MONTHS} prior monthly observations are required for causal features; got {len(values)}."
        )

    lag_1 = values[-1]
    lag_2 = values[-2]
    lag_3 = values[-3]
    recent_window = np.array([lag_3, lag_2, lag_1], dtype=float)
    rolling_mean_3 = float(np.mean(recent_window))
    rolling_std_3 = float(np.std(recent_window, ddof=0))
    anchor = max(rolling_mean_3, 1.0)

    lag_1_ratio = lag_1 / anchor
    lag_2_ratio = lag_2 / anchor
    lag_3_ratio = lag_3 / anchor
    rolling_cv_3 = rolling_std_3 / anchor
    mom_growth_1m = _safe_divide(lag_1 - lag_2, max(lag_2, 1.0), default=0.0)
    growth_2m = _safe_divide(lag_1 - lag_3, max(lag_3, 1.0), default=0.0)
    trend_slope_3m = (lag_1 - lag_3) / (2.0 * anchor)

    angle = 2.0 * math.pi * (int(target_month_number) / 12.0)
    month_sin = math.sin(angle)
    month_cos = math.cos(angle)

    return {
        "anchor_rolling_mean_3": rolling_mean_3,
        "revenue_lag_1": lag_1,
        "revenue_lag_2": lag_2,
        "revenue_lag_3": lag_3,
        "lag_1_ratio": float(lag_1_ratio),
        "lag_2_ratio": float(lag_2_ratio),
        "lag_3_ratio": float(lag_3_ratio),
        "rolling_cv_3": float(rolling_cv_3),
        "mom_growth_1m": float(np.clip(mom_growth_1m, -2.0, 5.0)),
        "growth_2m": float(np.clip(growth_2m, -2.0, 5.0)),
        "trend_slope_3m": float(np.clip(trend_slope_3m, -2.0, 2.0)),
        "month_sin": float(month_sin),
        "month_cos": float(month_cos),
    }


def create_supervised_revenue_features(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create strictly causal supervised training/evaluation rows from an ordered monthly DataFrame.

    Every feature at index `t` uses strictly `revenue[t-1], revenue[t-2], revenue[t-3]`
    and the calendar month index `month[t]`. Rows before `t = 3` are excluded cleanly
    without backfilling future values into early months.
    """
    if monthly_df.empty:
        return pd.DataFrame()

    ordered = monthly_df.sort_values(["year", "month"]).reset_index(drop=True).copy()
    if len(ordered) <= LOOKBACK_MONTHS:
        return pd.DataFrame()

    revenues = ordered["revenue"].astype(float).tolist()
    rows: list[dict[str, float | int | str]] = []

    for idx in range(LOOKBACK_MONTHS, len(ordered)):
        history = revenues[:idx]
        target_rev = max(0.0, float(revenues[idx]))
        target_month = int(ordered.loc[idx, "month"])
        feature_dict = build_feature_row_from_history(history, target_month_number=target_month)
        anchor = max(feature_dict["anchor_rolling_mean_3"], 1.0)
        feature_dict["year"] = int(ordered.loc[idx, "year"])
        feature_dict["month"] = target_month
        feature_dict["month_key"] = str(ordered.loc[idx, "month_key"])
        feature_dict["month_label"] = str(ordered.loc[idx, "month_label"])
        feature_dict["target_revenue"] = target_rev
        feature_dict["target_ratio"] = target_rev / anchor
        rows.append(feature_dict)

    return pd.DataFrame(rows)
