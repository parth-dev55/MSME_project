from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.business import Business
from app.repositories.financial_repository import FinancialRepository
from app.schemas.forecast import (
    ForecastRevenuePoint,
    FormulaBasisDto,
    HistoricalRevenuePoint,
    RevenueForecastResponse,
)
from app.utils.response import scale_money

MINIMUM_HISTORY_MONTHS = 3
W_LATEST = Decimal("0.5")
W_PREV = Decimal("0.3")
W_OLDEST = Decimal("0.2")

MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _format_month(y: int, m: int) -> str:
    return f"{MONTH_ABBR[m]} {y}"


def _next_month(y: int, m: int) -> tuple[int, int]:
    return (y + 1, 1) if m == 12 else (y, m + 1)


def compute_weighted_moving_average_forecast(
    currency: str,
    is_demo: bool,
    monthly_totals: dict[tuple[int, int], Decimal],
    horizon_months: int = 3,
) -> RevenueForecastResponse:
    ordered_keys = sorted(monthly_totals.keys())
    historical = [
        HistoricalRevenuePoint(
            month_key=f"{y:04d}-{m:02d}",
            month_label=_format_month(y, m),
            revenue=scale_money(monthly_totals[(y, m)]),
        )
        for (y, m) in ordered_keys
    ]

    input_period = (
        f"{historical[0].month_label} – {historical[-1].month_label}"
        if historical
        else "No historical observations"
    )

    limitations = [
        "Baseline weighted moving average (0.5 × M-1 + 0.3 × M-2 + 0.2 × M-3) does not model seasonality, inflation, or one-off orders.",
        "Projected revenue values are indicative baselines and have not been validated against held-out out-of-time actuals.",
    ]

    if len(historical) < MINIMUM_HISTORY_MONTHS:
        limitations.append(
            f"Minimum {MINIMUM_HISTORY_MONTHS} consecutive monthly inflow observations are required before generating a forecast."
        )
        return RevenueForecastResponse(
            currency=currency,
            is_synthetic_demo=is_demo,
            method="WEIGHTED_MOVING_AVERAGE_3M",
            model_name="WeightedMovingAverage(0.5/0.3/0.2)",
            model_version="baseline-3m-v1",
            ml_model_used=False,
            data_sufficiency_status="INSUFFICIENT_HISTORY",
            sufficient_history=False,
            history_months=len(historical),
            input_period=input_period,
            historical_series=historical,
            forecast_series=[],
            formula_basis=None,
            limitations=limitations,
        )

    m3, m2, m1 = historical[-3], historical[-2], historical[-1]
    v3, v2, v1 = m3.revenue, m2.revenue, m1.revenue
    cy, cm = ordered_keys[-1]

    safe_horizon = max(1, min(horizon_months, 12))
    forecasts: list[ForecastRevenuePoint] = []
    for _ in range(safe_horizon):
        cy, cm = _next_month(cy, cm)
        predicted = scale_money(v1 * W_LATEST + v2 * W_PREV + v3 * W_OLDEST)
        forecasts.append(ForecastRevenuePoint(
            month_key=f"{cy:04d}-{cm:02d}",
            month_label=_format_month(cy, cm),
            predicted_revenue=predicted,
            is_forecast=True,
        ))
        v3, v2, v1 = v2, v1, predicted

    basis = FormulaBasisDto(
        formula="0.5 × latest month + 0.3 × previous month + 0.2 × month before",
        latest_month_label=m1.month_label,
        latest_revenue=m1.revenue,
        previous_month_label=m2.month_label,
        previous_revenue=m2.revenue,
        two_months_ago_label=m3.month_label,
        two_months_ago_revenue=m3.revenue,
    )

    return RevenueForecastResponse(
        currency=currency,
        is_synthetic_demo=is_demo,
        method="WEIGHTED_MOVING_AVERAGE_3M",
        model_name="WeightedMovingAverage(0.5/0.3/0.2)",
        model_version="baseline-3m-v1",
        ml_model_used=False,
        data_sufficiency_status="BASELINE_FALLBACK_ONLY",
        sufficient_history=True,
        history_months=len(historical),
        input_period=input_period,
        historical_series=historical,
        forecast_series=forecasts,
        formula_basis=basis,
        limitations=limitations,
    )


class ForecastService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_revenue_forecast(
        self,
        business: Business,
        horizon_months: int = 3,
    ) -> RevenueForecastResponse:
        from app.ml.services.ml_forecast_service import MlForecastService

        return MlForecastService(self.db).get_forecast(business, horizon_months=horizon_months)
