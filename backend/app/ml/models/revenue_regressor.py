import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


MODEL_NAME = "RidgeRegression(alpha=1.0)"
BASELINE_NAME = "WeightedMovingAverage(0.5/0.3/0.2)"


def build_revenue_pipeline(alpha: float = 1.0) -> Pipeline:
    return Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", Ridge(alpha=alpha)),
    ])


def predict_weighted_moving_average_row(lag_1: float, lag_2: float, lag_3: float) -> float:
    return float(0.5 * lag_1 + 0.3 * lag_2 + 0.2 * lag_3)


def predict_weighted_moving_average_batch(x_df) -> np.ndarray:
    return (
        0.5 * x_df["lag_1"].to_numpy(dtype=float)
        + 0.3 * x_df["lag_2"].to_numpy(dtype=float)
        + 0.2 * x_df["lag_3"].to_numpy(dtype=float)
    )
