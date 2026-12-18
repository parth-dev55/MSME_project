from datetime import datetime, timezone
from pathlib import Path
import uuid

import joblib
import numpy as np
import pandas as pd

from app.ml.evaluation.regression_metrics import evaluate_regression_predictions
from app.ml.features.revenue_features import (
    REVENUE_FEATURE_COLUMNS,
    build_supervised_revenue_features,
)
from app.ml.models.revenue_regressor import (
    BASELINE_NAME,
    MODEL_NAME,
    build_revenue_pipeline,
    predict_weighted_moving_average_batch,
)
from app.ml.preprocessing.time_series import MIN_ML_MONTHS

ARTIFACTS_DIR = Path(__file__).resolve().parents[1] / "artifacts"


def get_revenue_artifact_path(business_id: uuid.UUID) -> Path:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    return ARTIFACTS_DIR / f"revenue_forecast_{business_id}.joblib"


def train_and_evaluate_revenue_model(
    df: pd.DataFrame,
    business_id: uuid.UUID,
    is_synthetic: bool,
) -> dict:
    """Train Ridge revenue regressor using strict chronological holdout validation."""
    if len(df) < MIN_ML_MONTHS:
        raise ValueError(
            f"At least {MIN_ML_MONTHS} monthly observations are required for ML training (found {len(df)})."
        )

    x_all, y_all, meta_df = build_supervised_revenue_features(df)
    n_samples = len(x_all)
    test_size = max(2, n_samples // 3)
    split_idx = n_samples - test_size
    if split_idx < 2:
        raise ValueError("Insufficient supervised samples for chronological train/test split.")

    x_train = x_all.iloc[:split_idx]
    y_train = y_all.iloc[:split_idx].to_numpy(dtype=float)
    x_test = x_all.iloc[split_idx:]
    y_test = y_all.iloc[split_idx:].to_numpy(dtype=float)

    # Fit strictly on training window only (zero test leakage)
    validation_pipeline = build_revenue_pipeline(alpha=1.0)
    validation_pipeline.fit(x_train, y_train)
    val_preds = np.clip(validation_pipeline.predict(x_test), 0.0, None)
    baseline_preds = np.clip(predict_weighted_moving_average_batch(x_test), 0.0, None)

    model_metrics = evaluate_regression_predictions(y_test, val_preds)
    baseline_metrics = evaluate_regression_predictions(y_test, baseline_preds)

    # Refit final inference pipeline on full supervised series after holdout validation
    final_pipeline = build_revenue_pipeline(alpha=1.0)
    final_pipeline.fit(x_all, y_all.to_numpy(dtype=float))

    regressor = final_pipeline.named_steps["regressor"]
    feature_weights = {
        col: round(float(coef), 2)
        for col, coef in zip(REVENUE_FEATURE_COLUMNS, regressor.coef_)
    }

    trained_at = datetime.now(timezone.utc)
    version = f"rev-ridge-v1.{trained_at.strftime('%Y%m%d%H%M%S')}"
    training_period = f"{meta_df.loc[0, 'month_label']} – {meta_df.loc[split_idx - 1, 'month_label']}"
    validation_period = f"{meta_df.loc[split_idx, 'month_label']} – {meta_df.loc[n_samples - 1, 'month_label']}"

    artifact = {
        "pipeline": final_pipeline,
        "feature_columns": REVENUE_FEATURE_COLUMNS,
        "model_name": MODEL_NAME,
        "model_version": version,
        "baseline_name": BASELINE_NAME,
        "trained_at": trained_at.isoformat(),
        "is_synthetic_data": is_synthetic,
        "history_months": int(len(df)),
        "last_observed_month_key": str(df.iloc[-1]["month_key"]),
        "training_period": training_period,
        "validation_period": validation_period,
        "train_samples": int(split_idx),
        "test_samples": int(test_size),
        "evaluation": {
            "model_mae": model_metrics["mae"],
            "model_rmse": model_metrics["rmse"],
            "model_mape_percent": model_metrics["mape_percent"],
            "baseline_mae": baseline_metrics["mae"],
            "baseline_rmse": baseline_metrics["rmse"],
            "baseline_mape_percent": baseline_metrics["mape_percent"],
            "beats_baseline": bool(model_metrics["rmse"] <= baseline_metrics["rmse"]),
        },
        "feature_weights": feature_weights,
    }

    artifact_path = get_revenue_artifact_path(business_id)
    joblib.dump(artifact, artifact_path)
    return artifact
