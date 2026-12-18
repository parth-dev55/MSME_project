from decimal import Decimal
from pydantic import BaseModel, Field


class RiskSignalRequest(BaseModel):
    business_id: str
    monthly_inflows: list[Decimal] = Field(default_factory=list)
    monthly_outflows: list[Decimal] = Field(default_factory=list)


class RiskSignalResponse(BaseModel):
    business_id: str
    status: str
    signals: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
