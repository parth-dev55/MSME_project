from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.dashboard import DashboardResponse
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.assessment_service import AssessmentService

router = APIRouter(tags=["dashboard"])


@router.get("/businesses/{business_id}/dashboard", response_model=DashboardResponse)
def get_dashboard(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> DashboardResponse:
    business, _, _ = ctx
    analytics = AnalyticsService(db)
    rev = analytics.get_revenue_analytics(business, from_date, to_date)
    wc = analytics.get_working_capital(business, to_date)
    readiness = AssessmentService(db).compute(business, from_date, to_date)
    alerts = AlertService(db).evaluate(business, from_date, to_date)

    return DashboardResponse(
        business_id=business.id,
        business_name=business.name,
        industry=business.industry,
        currency=business.currency,
        is_synthetic_demo=business.is_demo,
        period_start=rev.period_start,
        period_end=rev.period_end,
        last_updated=datetime.now(timezone.utc),
        total_revenue=rev.total_revenue,
        revenue_mom_percent=rev.revenue_mom_percent,
        total_expenses=rev.total_expenses,
        expense_mom_percent=rev.expense_mom_percent,
        net_cash_movement=rev.net_cash_movement,
        outstanding_receivables=wc.receivables_outstanding,
        pending_invoice_count=wc.pending_invoice_count,
        working_capital_proxy=wc.operating_working_capital_proxy,
        monthly_series=rev.monthly_series,
        readiness=readiness,
        alerts=alerts,
    )
