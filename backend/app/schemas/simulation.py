from datetime import datetime
from decimal import Decimal
import uuid
from pydantic import Field

from app.schemas import CamelModel


class SimulationRequest(CamelModel):
    revenue_change_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("-80"), le=Decimal("200"))
    expense_change_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("-80"), le=Decimal("200"))
    collection_improvement_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("-50"), le=Decimal("100"))
    inventory_change_percent: Decimal = Field(default=Decimal("0"), ge=Decimal("-80"), le=Decimal("200"))


class SimulationMetricsSnapshot(CamelModel):
    revenue: Decimal
    expenses: Decimal
    net_cash_movement: Decimal
    outstanding_receivables: Decimal
    inventory_value: Decimal
    working_capital_proxy: Decimal
    estimated_readiness_score: int | None


class SimulationDelta(CamelModel):
    revenue_delta: Decimal
    expense_delta: Decimal
    net_cash_delta: Decimal
    receivables_delta: Decimal
    working_capital_delta: Decimal
    score_delta: int


class SimulationResponse(CamelModel):
    id: uuid.UUID
    business_id: uuid.UUID
    is_simulated: bool = True
    assumptions: SimulationRequest
    baseline: SimulationMetricsSnapshot
    scenario: SimulationMetricsSnapshot
    delta: SimulationDelta
    notes: list[str]
    created_at: datetime
