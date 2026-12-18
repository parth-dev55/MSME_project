import numpy as np
import pandas as pd

REVENUE_FEATURE_COLUMNS = [
    "lag_1",
    "lag_2",
    "lag_3",
    "rolling_mean_3",
    "rolling_std_3",
    "mom_growth_1",
    "trend_index",
]


def compute_causal_feature_row(history_revenues: list[float], target_index: int) -> dict[str, float]:
    """Compute strictly causal features using ONLY observations prior to target_index."""
    lag_1 = float(history_revenues[-1])
    lag_2 = float(history_revenues[-2])
    lag_3 = float(history_revenues[-3])
    window = np.array([lag_1, lag_2, lag_3], dtype=float)
    rolling_mean_3 = float(np.mean(window))
    rolling_std_3 = float(np.std(window, ddof=0))
    denom = max(lag_2, 1.0)
    mom_growth_1 = float((lag_1 - lag_2) / denom)
    return {
        "lag_1": lag_1,
        "lag_2": lag_2,
        "lag_3": lag_3,
        "rolling_mean_3": rolling_mean_3,
        "rolling_std_3": rolling_std_3,
        "mom_growth_1": mom_growth_1,
        "trend_index": float(target_index),
    }


def build_supervised_revenue_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    """Build supervised lag/rolling/growth/volatility dataset with zero future leakage."""
    revenues = df["revenue"].astype(float).tolist()
    feature_rows: list[dict[str, float]] = []
    targets: list[float] = []
    meta_rows: list[dict] = []

    for idx in range(3, len(revenues)):
        past = revenues[:idx]
        feats = compute_causal_feature_row(past, idx)
        feature_rows.append(feats)
        targets.append(float(revenues[idx]))
        meta_rows.append({
            "month_key": df.loc[idx, "month_key"],
            "month_label": df.loc[idx, "month_label"],
        })

    x_df = pd.DataFrame(feature_rows, columns=REVENUE_FEATURE_COLUMNS)
    y_series = pd.Series(targets, name="target_revenue", dtype=float)
    meta_df = pd.DataFrame(meta_rows)
    return x_df, y_series, meta_df
