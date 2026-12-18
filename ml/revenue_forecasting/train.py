from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from ml.revenue_forecasting.evaluate import (
    chronological_train_val_test_split,
    compute_regression_metrics,
    predict_simple_moving_average,
    predict_weighted_moving_average,
    run_baseline_walk_forward,
    run_expanding_walk_forward_validation,
)
from ml.revenue_forecasting.feature_engineering import (
    CAUSAL_FEATURE_COLUMNS,
    create_supervised_revenue_features,
)
from ml.revenue_forecasting.preprocessing import (
    DEFAULT_DATASET_PATH,
    DEFAULT_DATASETS_DIR,
    PreprocessingConfig,
    run_preprocessing_pipeline,
)

DEFAULT_ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
MODEL_VERSION = "uci-retail-rf-v1"

# Exclude exact algebraic colinearity: (lag_1_ratio + lag_2_ratio + lag_3_ratio)/3 == 1.0 identically,
# and trend_slope_3m == (lag_1_ratio - lag_3_ratio)/2. Using orthogonal subset avoids rank deficiency.
MODEL_FEATURE_COLUMNS: list[str] = [
    "lag_1_ratio",
    "lag_2_ratio",
    "rolling_cv_3",
    "mom_growth_1m",
    "growth_2m",
    "month_sin",
    "month_cos",
]


class MovingAverageRatioRegressor(BaseEstimator, RegressorMixin):
    """Wrap MSME Pulse's 3-month weighted moving average inside sklearn's Estimator interface."""

    def __init__(self, weights: tuple[float, float, float] = (0.5, 0.3, 0.2)) -> None:
        self.weights = weights

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> "MovingAverageRatioRegressor":
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        arr = np.asarray(X, dtype=float)
        # X columns follow MODEL_FEATURE_COLUMNS: [0]=lag_1_ratio, [1]=lag_2_ratio,
        # and lag_3_ratio = 3.0 - lag_1_ratio - lag_2_ratio identically by rolling_mean_3 definition.
        lag1_ratio = arr[:, 0]
        lag2_ratio = arr[:, 1]
        lag3_ratio = 3.0 - lag1_ratio - lag2_ratio
        w1, w2, w3 = self.weights
        return w1 * lag1_ratio + w2 * lag2_ratio + w3 * lag3_ratio


def _build_candidate_factories() -> dict[str, tuple[str, Any]]:
    return {
        "WeightedMovingAverage": (
            "Weighted Moving Average (0.5/0.3/0.2)",
            lambda: MovingAverageRatioRegressor((0.5, 0.3, 0.2)),
        ),
        "LinearRegression": (
            "Linear Regression (Scaled Causal Features)",
            lambda: Pipeline(
                [
                    ("scaler", StandardScaler()),
                    ("regressor", LinearRegression()),
                ]
            ),
        ),
        "RandomForest": (
            "Random Forest Regressor",
            lambda: RandomForestRegressor(
                n_estimators=120,
                max_depth=3,
                min_samples_leaf=1,
                random_state=42,
            ),
        ),
        "XGBoost": (
            "XGBoost Regressor",
            lambda: XGBRegressor(
                n_estimators=60,
                max_depth=2,
                learning_rate=0.08,
                subsample=1.0,
                colsample_bytree=0.9,
                reg_lambda=2.0,
                random_state=42,
                objective="reg:squarederror",
                verbosity=0,
            ),
        ),
    }


def _reconstruct_revenue_predictions(
    model: Any,
    df_slice: pd.DataFrame,
    feature_columns: list[str],
) -> np.ndarray:
    x_mat = df_slice[feature_columns].to_numpy(dtype=float)
    pred_ratios = np.clip(model.predict(x_mat), 0.2, 3.0)
    anchors = df_slice["anchor_rolling_mean_3"].to_numpy(dtype=float)
    return np.maximum(0.0, pred_ratios * anchors)


def train_and_evaluate_uci_pipeline(
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
    datasets_dir: Path | str = DEFAULT_DATASETS_DIR,
    artifacts_dir: Path | str = DEFAULT_ARTIFACTS_DIR,
    force_reprocess: bool = False,
) -> dict[str, Any]:
    """
    Execute Phases 1-5 on the UCI Online Retail dataset:
      1. Clean and aggregate monthly revenue (or load cleaned monthly_revenue.csv)
      2. Build strictly causal lag/rolling/growth/calendar features
      3. Chronologically split into Train / Val / Test (zero random shuffle)
      4. Evaluate Weighted Moving Average, Linear Regression, Random Forest, and XGBoost
         across Train, Validation, Held-out Test, and Expanding Walk-Forward Validation
      5. Select best model on Validation/Walk-Forward RMSE, refit on all 9 supervised UCI rows,
         and save joblib bundle + configs + evaluation report.
    """
    ds_dir = Path(datasets_dir)
    art_dir = Path(artifacts_dir)
    art_dir.mkdir(parents=True, exist_ok=True)

    cfg = PreprocessingConfig()
    monthly_csv = ds_dir / "monthly_revenue.csv"
    quality_json = ds_dir / "data_quality_report.json"

    if force_reprocess or not monthly_csv.exists() or not quality_json.exists():
        monthly_df, quality_report = run_preprocessing_pipeline(
            dataset_path=dataset_path,
            output_dir=ds_dir,
            config=cfg,
        )
    else:
        monthly_df = pd.read_csv(monthly_csv)
        quality_report = json.loads(quality_json.read_text(encoding="utf-8"))

    supervised_df = create_supervised_revenue_features(monthly_df)
    train_df, val_df, test_df = chronological_train_val_test_split(
        supervised_df,
        train_size=5,
        val_size=2,
    )

    candidate_factories = _build_candidate_factories()
    model_results: list[dict[str, Any]] = []

    simple_ma_val_metrics = compute_regression_metrics(
        val_df["target_revenue"].to_numpy(dtype=float),
        predict_simple_moving_average(val_df),
    )
    simple_ma_test_metrics = compute_regression_metrics(
        test_df["target_revenue"].to_numpy(dtype=float),
        predict_simple_moving_average(test_df),
    )
    simple_ma_wf = run_baseline_walk_forward(supervised_df, predict_simple_moving_average, min_train_size=5)

    for model_key, (display_name, factory) in candidate_factories.items():
        estimator = factory()
        x_train = train_df[MODEL_FEATURE_COLUMNS].to_numpy(dtype=float)
        y_train = train_df["target_ratio"].to_numpy(dtype=float)
        estimator.fit(x_train, y_train)

        train_preds = _reconstruct_revenue_predictions(estimator, train_df, MODEL_FEATURE_COLUMNS)
        val_preds = _reconstruct_revenue_predictions(estimator, val_df, MODEL_FEATURE_COLUMNS)

        # For final test evaluation, refit strictly on chronological train + val (no leakage into test)
        train_val_df = pd.concat([train_df, val_df], ignore_index=True)
        estimator_tv = factory()
        estimator_tv.fit(
            train_val_df[MODEL_FEATURE_COLUMNS].to_numpy(dtype=float),
            train_val_df["target_ratio"].to_numpy(dtype=float),
        )
        test_preds = _reconstruct_revenue_predictions(estimator_tv, test_df, MODEL_FEATURE_COLUMNS)

        train_metrics = compute_regression_metrics(train_df["target_revenue"].to_numpy(dtype=float), train_preds)
        val_metrics = compute_regression_metrics(val_df["target_revenue"].to_numpy(dtype=float), val_preds)
        test_metrics = compute_regression_metrics(test_df["target_revenue"].to_numpy(dtype=float), test_preds)

        if model_key == "WeightedMovingAverage":
            wf_result = run_baseline_walk_forward(supervised_df, predict_weighted_moving_average, min_train_size=5)
        else:
            wf_result = run_expanding_walk_forward_validation(
                supervised_df,
                model_factory=factory,
                feature_columns=MODEL_FEATURE_COLUMNS,
                min_train_size=5,
            )

        model_results.append(
            {
                "model_key": model_key,
                "model_name": display_name,
                "is_baseline": model_key == "WeightedMovingAverage",
                "train_metrics": train_metrics,
                "validation_metrics": val_metrics,
                "test_metrics": test_metrics,
                "walk_forward_metrics": wf_result["metrics"],
                "walk_forward_steps": wf_result["steps"],
                "test_predictions": [
                    {
                        "month_key": str(row["month_key"]),
                        "actual_revenue": round(float(row["target_revenue"]), 2),
                        "predicted_revenue": round(float(test_preds[idx]), 2),
                    }
                    for idx, (_, row) in enumerate(test_df.iterrows())
                ],
            }
        )

    baseline_entry = next(item for item in model_results if item["model_key"] == "WeightedMovingAverage")
    baseline_val_rmse = float(baseline_entry["validation_metrics"]["rmse"] or 1e12)
    baseline_test_rmse = float(baseline_entry["test_metrics"]["rmse"] or 1e12)
    baseline_wf_rmse = float(baseline_entry["walk_forward_metrics"]["rmse"] or 1e12)

    ml_candidates = [item for item in model_results if not item["is_baseline"]]
    best_ml_candidate = min(
        ml_candidates,
        key=lambda item: float(item["walk_forward_metrics"]["rmse"] or 1e12),
    )
    overall_best = min(
        model_results,
        key=lambda item: float(item["walk_forward_metrics"]["rmse"] or 1e12),
    )

    ml_beats_baseline_on_val = float(best_ml_candidate["validation_metrics"]["rmse"] or 1e12) < baseline_val_rmse
    ml_beats_baseline_on_test = float(best_ml_candidate["test_metrics"]["rmse"] or 1e12) < baseline_test_rmse
    ml_beats_baseline_on_wf = float(best_ml_candidate["walk_forward_metrics"]["rmse"] or 1e12) < baseline_wf_rmse

    for item in model_results:
        item["beats_baseline_on_val"] = float(item["validation_metrics"]["rmse"] or 1e12) < baseline_val_rmse
        item["beats_baseline_on_test"] = float(item["test_metrics"]["rmse"] or 1e12) < baseline_test_rmse
        item["beats_baseline_on_walk_forward"] = (
            float(item["walk_forward_metrics"]["rmse"] or 1e12) < baseline_wf_rmse
        )

    deployed_key = overall_best["model_key"]
    deployed_factory = candidate_factories[deployed_key][1]
    deployed_estimator = deployed_factory()
    deployed_estimator.fit(
        supervised_df[MODEL_FEATURE_COLUMNS].to_numpy(dtype=float),
        supervised_df["target_ratio"].to_numpy(dtype=float),
    )

    # Also fit best ML regressor explicitly for artifact completeness
    best_ml_factory = candidate_factories[best_ml_candidate["model_key"]][1]
    best_ml_estimator = best_ml_factory()
    best_ml_estimator.fit(
        supervised_df[MODEL_FEATURE_COLUMNS].to_numpy(dtype=float),
        supervised_df["target_ratio"].to_numpy(dtype=float),
    )

    trained_at = datetime.now(timezone.utc).isoformat()
    version_tag = f"uci-retail-{deployed_key.lower()}-v1"

    limitations = [
        "Trained on the UCI Online Retail dataset (Dec 2010 - Nov 2011; 12 complete monthly observations after excluding partial Dec 2011).",
        "After 3-month strictly causal lookback lag construction, only 9 supervised monthly points remain (5 Train, 2 Validation, 2 Test). Not sufficient for production readiness.",
        "On the initial 2-month static validation split (trained on Mar-Jul 2011 only), Weighted Moving Average outperformed all ML models until Sep 2011 growth entered the expanding training window.",
        "Dataset represents one UK e-commerce retail/wholesale business with strong November Q4 seasonal ramp; cross-MSME forecasts rely on causal ratio scaling rather than business-specific multi-year seasonality.",
        "Indicative forecast only — do not use as official bank credit scoring or guaranteed financial projection.",
    ]

    artifact_bundle = {
        "model": deployed_estimator,
        "best_ml_model": best_ml_estimator,
        "selected_model_key": deployed_key,
        "selected_model_name": overall_best["model_name"],
        "best_ml_model_key": best_ml_candidate["model_key"],
        "best_ml_model_name": best_ml_candidate["model_name"],
        "model_version": version_tag,
        "trained_at": trained_at,
        "target_mode": "relative_to_rolling_mean_3",
        "feature_columns": MODEL_FEATURE_COLUMNS,
        "all_engineered_columns": CAUSAL_FEATURE_COLUMNS,
        "preprocessing_config": cfg.to_dict(),
        "selection_criterion": "Lowest expanding-window walk-forward RMSE across out-of-sample months (2011-08 to 2011-11).",
        "selection_summary": {
            "selected_overall_model": overall_best["model_name"],
            "selected_overall_key": deployed_key,
            "best_ml_candidate": best_ml_candidate["model_name"],
            "ml_beats_baseline_on_val": ml_beats_baseline_on_val,
            "ml_beats_baseline_on_test": ml_beats_baseline_on_test,
            "ml_beats_baseline_on_walk_forward": ml_beats_baseline_on_wf,
        },
        "training_period": f"{monthly_df['month_key'].iloc[0]} to {monthly_df['month_key'].iloc[-1]}",
        "validation_period": f"{val_df['month_key'].iloc[0]} to {val_df['month_key'].iloc[-1]}",
        "test_period": f"{test_df['month_key'].iloc[0]} to {test_df['month_key'].iloc[-1]}",
        "limitations": limitations,
    }

    model_joblib_path = art_dir / "revenue_forecast_model.joblib"
    preproc_json_path = art_dir / "preprocessing_config.json"
    feature_list_json_path = art_dir / "feature_list.json"
    metadata_json_path = art_dir / "model_metadata.json"
    evaluation_json_path = art_dir / "evaluation_report.json"

    joblib.dump(artifact_bundle, model_joblib_path)
    preproc_json_path.write_text(json.dumps(cfg.to_dict(), indent=2), encoding="utf-8")
    feature_list_json_path.write_text(
        json.dumps(
            {
                "model_feature_columns": MODEL_FEATURE_COLUMNS,
                "all_engineered_columns": CAUSAL_FEATURE_COLUMNS,
                "target_definition": "target_ratio = revenue_t / rolling_mean_3(t); prediction = predicted_ratio * rolling_mean_3(t)",
                "causality_guarantee": "Every feature at index t is computed strictly from months <= t-1 plus target calendar month sin/cos.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    evaluation_report = {
        "generated_at_utc": trained_at,
        "dataset": {
            "name": cfg.dataset_name,
            "source_url": cfg.source_url,
            "raw_rows": quality_report["raw_shape"]["rows"],
            "clean_rows": quality_report["cleaning_summary"]["clean_line_items_retained"],
            "complete_months": int(len(monthly_df)),
            "supervised_rows": int(len(supervised_df)),
            "complete_month_range": f"{monthly_df['month_key'].iloc[0]} to {monthly_df['month_key'].iloc[-1]}",
            "excluded_partial_months": quality_report["monthly_aggregation"]["excluded_partial_months"],
        },
        "splits": {
            "method": "Chronological split (zero random shuffling) + expanding walk-forward validation",
            "train_months": train_df["month_key"].tolist(),
            "validation_months": val_df["month_key"].tolist(),
            "test_months": test_df["month_key"].tolist(),
        },
        "simple_3m_ma_reference": {
            "validation_metrics": simple_ma_val_metrics,
            "test_metrics": simple_ma_test_metrics,
            "walk_forward_metrics": simple_ma_wf["metrics"],
        },
        "model_comparison": model_results,
        "selection": {
            "criterion": artifact_bundle["selection_criterion"],
            "selected_model_key": deployed_key,
            "selected_model_name": overall_best["model_name"],
            "best_ml_model_key": best_ml_candidate["model_key"],
            "best_ml_model_name": best_ml_candidate["model_name"],
            "model_version": version_tag,
            "ml_beats_baseline_on_val": ml_beats_baseline_on_val,
            "ml_beats_baseline_on_test": ml_beats_baseline_on_test,
            "ml_beats_baseline_on_walk_forward": ml_beats_baseline_on_wf,
            "selected_model_test_metrics": overall_best["test_metrics"],
            "selected_model_val_metrics": overall_best["validation_metrics"],
            "selected_model_walk_forward_metrics": overall_best["walk_forward_metrics"],
        },
        "production_readiness": {
            "is_production_ready": False,
            "reason": (
                "Only 12 complete monthly observations (9 supervised lag rows) exist in the UCI Online Retail dataset, "
                "which is below the 24-36+ monthly observations required for robust seasonal/regime ML validation."
            ),
        },
        "limitations": limitations,
    }

    metadata_report = {
        "model_version": version_tag,
        "selected_model_key": deployed_key,
        "selected_model_name": overall_best["model_name"],
        "best_ml_model_key": best_ml_candidate["model_key"],
        "best_ml_model_name": best_ml_candidate["model_name"],
        "trained_at": trained_at,
        "target_mode": "relative_to_rolling_mean_3",
        "feature_columns": MODEL_FEATURE_COLUMNS,
        "artifact_files": {
            "model_joblib": str(model_joblib_path),
            "preprocessing_config": str(preproc_json_path),
            "feature_list": str(feature_list_json_path),
            "evaluation_report": str(evaluation_json_path),
            "model_metadata": str(metadata_json_path),
        },
        "limitations": limitations,
    }

    evaluation_json_path.write_text(json.dumps(evaluation_report, indent=2), encoding="utf-8")
    metadata_json_path.write_text(json.dumps(metadata_report, indent=2), encoding="utf-8")

    return evaluation_report


if __name__ == "__main__":
    report = train_and_evaluate_uci_pipeline()
    print("=== UCI Revenue Forecasting Training & Chronological Evaluation ===")
    print(f"Complete months: {report['dataset']['complete_months']} ({report['dataset']['complete_month_range']})")
    print(f"Train months:      {report['splits']['train_months']}")
    print(f"Validation months: {report['splits']['validation_months']}")
    print(f"Test months:       {report['splits']['test_months']}")
    print("\nModel Comparison (Currency Units: GBP):")
    for row in report["model_comparison"]:
        val_m = row["validation_metrics"]
        test_m = row["test_metrics"]
        wf_m = row["walk_forward_metrics"]
        print(
            f"- {row['model_name']:42s} | "
            f"Val RMSE={val_m['rmse']:10.2f} MAPE={val_m['mape_percent']:5.2f}% | "
            f"Test MAE={test_m['mae']:10.2f} RMSE={test_m['rmse']:10.2f} MAPE={test_m['mape_percent']:5.2f}% | "
            f"WF RMSE={wf_m['rmse']:10.2f}"
        )
    print("\nSelection:", json.dumps(report["selection"], indent=2))
