from datetime import date
from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.report import FinancialHealthReportResponse
from app.services.report_service import ReportService

router = APIRouter(tags=["reports"])


@router.get("/businesses/{business_id}/reports/financial-health", response_model=FinancialHealthReportResponse)
def get_financial_health_report(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> FinancialHealthReportResponse:
    business, _, _ = ctx
    return ReportService(db).build_report(business, from_date, to_date)


@router.get("/businesses/{business_id}/reports/financial-health/download")
def download_financial_health_report(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> Response:
    business, _, _ = ctx
    report = ReportService(db).build_report(business, from_date, to_date)
    payload = report.model_dump_json(indent=2, by_alias=True)
    safe_slug = business.name.lower().replace(" ", "-")
    return Response(
        content=payload,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_slug}-financial-health.json"'
        },
    )
