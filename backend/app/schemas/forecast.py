from decimal import Decimal

from app.schemas import CamelModel


class HistoricalRevenuePoint(CamelModel):
    month_key: str
    month_label: str
    revenue: Decimal


class ForecastRevenuePoint(CamelModel):
    month_key: str
    month_label: str
    predicted_revenue: Decimal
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
    sufficient_history: bool
    history_months: int
    input_period: str
    historical_series: list[HistoricalRevenuePoint]
    forecast_series: list[ForecastRevenuePoint]
    formula_basis: FormulaBasisDto | None
    limitations: list[str]
