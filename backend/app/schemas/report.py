from datetime import date, datetime
from decimal import Decimal
import uuid

from app.schemas import CamelModel
from app.schemas.alert import RiskAlertResponse
from app.schemas.assessment import ReadinessAssessmentResponse
from app.schemas.forecast import RevenueForecastResponse


class RecommendationItem(CamelModel):
    id: str
    category: str
    priority: str
    title: str
    rationale: str
    suggested_action: str
    metric_reference: str
    source: str


class RecommendationsResponse(CamelModel):
    business_id: uuid.UUID
    generated_at: datetime
    ai_enhanced: bool
    provider: str
    items: list[RecommendationItem]
    limitations: list[str]


class FinancialHealthReportResponse(CamelModel):
    business_id: uuid.UUID
    business_name: str
    industry: str
    currency: str
    is_synthetic_demo: bool
    period_start: date
    period_end: date
    generated_at: datetime
    disclaimer: str
    summary_kpis: dict[str, Decimal | int | None]
    readiness: ReadinessAssessmentResponse
    alerts: list[RiskAlertResponse]
    forecast: RevenueForecastResponse
    recommendations: list[RecommendationItem]
