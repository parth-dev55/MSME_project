from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.ml.schemas.forecast_ml import (
    ModelEvaluationSummary,
    UciDatasetSummary,
    UciModelComparisonRow,
)
from app.schemas import CamelModel


class HistoricalRevenuePoint(CamelModel):
    month_key: str
    month_label: str
    revenue: Decimal
    expenses: Decimal = Decimal("0.00")
    predicted_backtest_revenue: Decimal | None = None


class ForecastRevenuePoint(CamelModel):
    month_key: str
    month_label: str
    predicted_revenue: Decimal
    baseline_revenue: Decimal | None = None
    expected_expenses_estimate: Decimal | None = None
    expected_net_cash_movement: Decimal | None = None
    is_forecast: bool = True


class FormulaBasisDto(CamelModel):
    formula: str
    latest_month_label: str
    latest_revenue: Decimal
    previous_month_label: str
    previous_revenue: Decimal
    two_months_ago_label: str
    two_months_ago_revenue: Decimal


class RevenueForecastResponse(CamelModel):
    currency: str
    is_synthetic_demo: bool
    method: str
    model_name: str
    model_version: str
    ml_model_used: bool
    data_sufficiency_status: str
    sufficient_history: bool
    history_months: int
    input_period: str
    training_period: str | None = None
    validation_period: str | None = None
    forecast_period: str | None = None
    trained_at: datetime | None = None
    prediction_timestamp: datetime | None = None
    evaluation: ModelEvaluationSummary | None = None
    dataset_summary: UciDatasetSummary | None = None
    model_comparison: list[UciModelComparisonRow] = Field(default_factory=list)
    historical_series: list[HistoricalRevenuePoint]
    forecast_series: list[ForecastRevenuePoint]
    formula_basis: FormulaBasisDto | None
    limitations: list[str]
