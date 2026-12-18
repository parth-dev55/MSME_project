from datetime import datetime
import uuid
from pydantic import Field

from app.schemas import CamelModel


class CreateBusinessRequest(CamelModel):
    name: str = Field(..., min_length=1, max_length=160)
    industry: str = Field(..., min_length=1, max_length=120)
    business_type: str = Field(..., min_length=1, max_length=80)
    currency: str = Field(default="INR", max_length=10)
    financial_year_start: int = Field(default=4, ge=1, le=12)


class UpdateBusinessRequest(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    industry: str | None = Field(default=None, min_length=1, max_length=120)
    business_type: str | None = Field(default=None, min_length=1, max_length=80)
    currency: str | None = Field(default=None, max_length=10)
    financial_year_start: int | None = Field(default=None, ge=1, le=12)


class BusinessResponse(CamelModel):
    id: uuid.UUID
    name: str
    industry: str
    business_type: str
    currency: str
    financial_year_start: int
    is_demo: bool
    created_at: datetime
