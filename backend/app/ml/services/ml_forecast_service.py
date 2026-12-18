from datetime import datetime, timezone
from decimal import Decimal

import numpy as np
from sqlalchemy.orm import Session

from app.ml.data.revenue_loader import load_monthly_revenue_dataframe
from app.ml.inference.uci_predictor import (
    MONTH_ABBR,
    _next_year_month,
    build_uci_dataset_summary_and_comparison,
    evaluate_business_backtest_with_uci_model,
    load_uci_bundle_and_report,
    predict_future_with_uci_model,
    preprocess_business_series,
    retrain_uci_forecast_pipeline,
)
from app.ml.models.revenue_regressor import BASELINE_NAME, predict_weighted_moving_average_row
from app.ml.preprocessing.time_series import MIN_BASELINE_MONTHS, MIN_ML_MONTHS
from app.ml.schemas.forecast_ml import BusinessMlEvaluationResponse
from app.models.business import Business
from app.schemas.forecast import (
    ForecastRevenuePoint,
    FormulaBasisDto,
    HistoricalRevenuePoint,
    RevenueForecastResponse,
)
from app.utils.response import scale_money

MODEL_LIMITATIONS = [
    "Pre-trained on the UCI Online Retail dataset (Dec 2010 - Nov 2011; 12 complete monthly observations after excluding partial Dec 2011) — NOT production-ready without 24-36+ business-specific months.",
    "Applied to this business via causal rolling-mean ratio scaling so historical actuals of any currency magnitude remain strictly separated from predicted outputs.",
    "Multi-month forecasts feed model predictions sequentially into trailing lag windows, so uncertainty increases with forecast horizon length.",
    "Expected net cash movement assumes trailing 3-month average cash outflow and should not replace deterministic accounting statements or official credit underwriting.",
]


class MlForecastService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_forecast(
        self,
        business: Business,
        horizon_months: int = 3,
        force_retrain: bool = False,
    ) -> RevenueForecastResponse:
        raw_df = load_monthly_revenue_dataframe(self.db, business.id)
        df = preprocess_business_series(raw_df)
        is_synthetic = bool(business.is_demo)
        now = datetime.now(timezone.utc)
        history_months = int(len(df))

        bundle, report = (
            retrain_uci_forecast_pipeline()
            if force_retrain
            else load_uci_bundle_and_report()
        )
        dataset_summary, model_comparison = build_uci_dataset_summary_and_comparison(report)

        if history_months == 0:
            return RevenueForecastResponse(
                currency=business.currency,
                is_synthetic_demo=is_synthetic,
                method="INSUFFICIENT_HISTORY",
                model_name=str(bundle["selected_model_name"]),
                model_version=str(bundle["model_version"]),
                ml_model_used=False,
                data_sufficiency_status="INSUFFICIENT_HISTORY",
                sufficient_history=False,
                history_months=0,
                input_period="No historical transactions found",
                prediction_timestamp=now,
                dataset_summary=dataset_summary,
                model_comparison=model_comparison,
                historical_series=[],
                forecast_series=[],
                formula_basis=None,
                limitations=[
                    "No revenue transactions exist for this business yet. Upload at least 3 monthly periods for baseline forecasting or 6+ months for ML inference.",
                    *MODEL_LIMITATIONS,
                ],
            )

        input_period = f"{df.iloc[0]['month_label']} – {df.iloc[-1]['month_label']}"
        base_historical_points = [
            HistoricalRevenuePoint(
                month_key=str(row["month_key"]),
                month_label=str(row["month_label"]),
                revenue=scale_money(row["revenue"]),
                expenses=scale_money(row["expenses"]),
            )
            for _, row in df.iterrows()
        ]

        if history_months < MIN_BASELINE_MONTHS:
            return RevenueForecastResponse(
                currency=business.currency,
                is_synthetic_demo=is_synthetic,
                method="INSUFFICIENT_HISTORY",
                model_name=str(bundle["selected_model_name"]),
                model_version=str(bundle["model_version"]),
                ml_model_used=False,
                data_sufficiency_status="INSUFFICIENT_HISTORY",
                sufficient_history=False,
                history_months=history_months,
                input_period=input_period,
                prediction_timestamp=now,
                dataset_summary=dataset_summary,
                model_comparison=model_comparison,
                historical_series=base_historical_points,
                forecast_series=[],
                formula_basis=None,
                limitations=[
                    f"Only {history_months} monthly observation(s) available. At least {MIN_BASELINE_MONTHS} months are required for causal lag baseline and {MIN_ML_MONTHS} months for ML inference.",
                    *MODEL_LIMITATIONS,
                ],
            )

        formula_basis = FormulaBasisDto(
            formula="Forecast(t) = 0.5 × Revenue(t-1) + 0.3 × Revenue(t-2) + 0.2 × Revenue(t-3)",
            latest_month_label=str(df.iloc[-1]["month_label"]),
            latest_revenue=scale_money(df.iloc[-1]["revenue"]),
            previous_month_label=str(df.iloc[-2]["month_label"]),
            previous_revenue=scale_money(df.iloc[-2]["revenue"]),
            two_months_ago_label=str(df.iloc[-3]["month_label"]),
            two_months_ago_revenue=scale_money(df.iloc[-3]["revenue"]),
        )

        # Fallback to deterministic weighted moving average if business has 3..5 months
        if history_months < MIN_ML_MONTHS:
            baseline_history = df["revenue"].astype(float).tolist()
            expenses = df["expenses"].astype(float).tolist()
            exp_est = scale_money(float(np.mean(expenses[-3:])) if expenses else 0.0)
            cy, cm = int(df.iloc[-1]["year"]), int(df.iloc[-1]["month"])
            forecast_series: list[ForecastRevenuePoint] = []
            for _ in range(max(1, min(horizon_months, 12))):
                cy, cm = _next_year_month(cy, cm)
                pred_val = predict_weighted_moving_average_row(
                    baseline_history[-1], baseline_history[-2], baseline_history[-3]
                )
                baseline_history.append(pred_val)
                pred_dec = scale_money(pred_val)
                forecast_series.append(
                    ForecastRevenuePoint(
                        month_key=f"{cy:04d}-{cm:02d}",
                        month_label=f"{MONTH_ABBR[cm]} {cy}",
                        predicted_revenue=pred_dec,
                        baseline_revenue=pred_dec,
                        expected_expenses_estimate=exp_est,
                        expected_net_cash_movement=scale_money(pred_dec - exp_est),
                        is_forecast=True,
                    )
                )

            forecast_period = f"{forecast_series[0].month_label} – {forecast_series[-1].month_label}"
            return RevenueForecastResponse(
                currency=business.currency,
                is_synthetic_demo=is_synthetic,
                method="WEIGHTED_MOVING_AVERAGE_3M",
                model_name=BASELINE_NAME,
                model_version="baseline-wma-v1",
                ml_model_used=False,
                data_sufficiency_status="BASELINE_FALLBACK_ONLY",
                sufficient_history=True,
                history_months=history_months,
                input_period=input_period,
                forecast_period=forecast_period,
                prediction_timestamp=now,
                dataset_summary=dataset_summary,
                model_comparison=model_comparison,
                historical_series=base_historical_points,
                forecast_series=forecast_series,
                formula_basis=formula_basis,
                limitations=[
                    f"Business has {history_months} monthly observations (minimum {MIN_ML_MONTHS} required for causal ML inference); using deterministic Weighted Moving Average baseline instead.",
                    *MODEL_LIMITATIONS,
                ],
            )

        # >= 6 months: apply saved UCI Online Retail trained joblib model + causal backtest
        backtest_preds, eval_summary = evaluate_business_backtest_with_uci_model(
            df=df,
            bundle=bundle,
            report=report,
            business_currency=business.currency,
            is_synthetic=is_synthetic,
        )
        historical_points = [
            HistoricalRevenuePoint(
                month_key=str(row["month_key"]),
                month_label=str(row["month_label"]),
                revenue=scale_money(row["revenue"]),
                expenses=scale_money(row["expenses"]),
                predicted_backtest_revenue=(
                    scale_money(backtest_preds[idx]) if backtest_preds[idx] is not None else None
                ),
            )
            for idx, (_, row) in enumerate(df.iterrows())
        ]

        raw_forecast_points = predict_future_with_uci_model(df, bundle, horizon_months=horizon_months)
        forecast_series = [ForecastRevenuePoint(**pt) for pt in raw_forecast_points]
        forecast_period = f"{forecast_series[0].month_label} – {forecast_series[-1].month_label}"

        limitations = list(MODEL_LIMITATIONS)
        if not eval_summary.beats_baseline:
            limitations.insert(
                0,
                f"On this business's own causal backtest window, the UCI-trained {bundle['selected_model_name']} "
                "did not outperform Weighted Moving Average; compare both series before planning.",
            )
        if is_synthetic:
            limitations.insert(
                0,
                "This business workspace uses synthetic demo ledger transactions; outputs are illustrative only.",
            )

        return RevenueForecastResponse(
            currency=business.currency,
            is_synthetic_demo=is_synthetic,
            method="UCI_ONLINE_RETAIL_ML_FORECAST",
            model_name=str(bundle["selected_model_name"]),
            model_version=str(bundle["model_version"]),
            ml_model_used=True,
            data_sufficiency_status="SUFFICIENT_FOR_ML",
            sufficient_history=True,
            history_months=history_months,
            input_period=input_period,
            training_period=eval_summary.training_period,
            validation_period=eval_summary.validation_period,
            forecast_period=forecast_period,
            trained_at=eval_summary.trained_at,
            prediction_timestamp=now,
            evaluation=eval_summary,
            dataset_summary=dataset_summary,
            model_comparison=model_comparison,
            historical_series=historical_points,
            forecast_series=forecast_series,
            formula_basis=formula_basis,
            limitations=limitations,
        )

    def get_evaluation_summary(self, business: Business) -> BusinessMlEvaluationResponse:
        forecast_resp = self.get_forecast(business, horizon_months=3, force_retrain=False)
        models = [forecast_resp.evaluation] if forecast_resp.evaluation else []
        return BusinessMlEvaluationResponse(
            business_id=str(business.id),
            is_synthetic_demo=bool(business.is_demo),
            models=models,
            dataset_summary=forecast_resp.dataset_summary,
            uci_model_comparison=forecast_resp.model_comparison,
            limitations=forecast_resp.limitations,
        )
