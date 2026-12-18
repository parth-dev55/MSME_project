from datetime import date, datetime
import uuid

from app.schemas import CamelModel


class FactorScoreDto(CamelModel):
    name: str
    label: str
    weight: int
    score: int | None
    status: str
    explanation: str


class ReadinessAssessmentResponse(CamelModel):
    id: uuid.UUID | None = None
    assessment_type: str = "INDICATIVE_READINESS"
    assessment_version: str
    score: int | None
    band: str
    status_label: str
    headline: str
    summary: str
    data_completeness: int
    period_start: date
    period_end: date
    created_at: datetime
    factors: list[FactorScoreDto]
    limitations: list[str]
