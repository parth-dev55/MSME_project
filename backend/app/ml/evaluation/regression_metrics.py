import numpy as np
from sklearn.metrics import mean_absolute_error, root_mean_squared_error


def evaluate_regression_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float | None]:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(root_mean_squared_error(y_true, y_pred))

    nonzero_mask = y_true > 0
    mape: float | None = None
    if np.any(nonzero_mask):
        mape = float(
            np.mean(np.abs((y_true[nonzero_mask] - y_pred[nonzero_mask]) / y_true[nonzero_mask])) * 100.0
        )

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "mape_percent": round(mape, 2) if mape is not None else None,
    }
