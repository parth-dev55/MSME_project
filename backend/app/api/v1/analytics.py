from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.dashboard import (
    CashFlowAnalyticsResponse,
    RevenueAnalyticsResponse,
    WorkingCapitalResponse,
)
from app.services.analytics_service import AnalyticsService

router = APIRouter(tags=["analytics"])


@router.get("/businesses/{business_id}/analytics/revenue", response_model=RevenueAnalyticsResponse)
def revenue_analytics(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> RevenueAnalyticsResponse:
    business, _, _ = ctx
    return AnalyticsService(db).get_revenue_analytics(business, from_date, to_date)


@router.get("/businesses/{business_id}/analytics/cash-flow", response_model=CashFlowAnalyticsResponse)
def cash_flow_analytics(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> CashFlowAnalyticsResponse:
    business, _, _ = ctx
    return AnalyticsService(db).get_cash_flow_analytics(business, from_date, to_date)


@router.get("/businesses/{business_id}/analytics/working-capital", response_model=WorkingCapitalResponse)
def working_capital_analytics(
    as_of: date | None = Query(default=None, alias="asOf"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> WorkingCapitalResponse:
    business, _, _ = ctx
    return AnalyticsService(db).get_working_capital(business, as_of)
