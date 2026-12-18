from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class MonthlyObservation(BaseModel):
    month: date
    revenue: Decimal = Field(..., ge=0)


class ForecastRequest(BaseModel):
    business_id: str
    horizon_months: int = Field(default=3, ge=1, le=12)
    observations: list[MonthlyObservation] = Field(default_factory=list)


class ForecastPoint(BaseModel):
    month: date
    predicted_revenue: Decimal
    is_forecast: bool = True


class ForecastResponse(BaseModel):
    business_id: str
    method: str
    sufficient_history: bool
    forecast: list[ForecastPoint] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
