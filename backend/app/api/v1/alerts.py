from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.alert import RiskAlertResponse
from app.services.alert_service import AlertService

router = APIRouter(tags=["alerts"])


@router.get("/businesses/{business_id}/alerts", response_model=list[RiskAlertResponse])
def list_alerts(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> list[RiskAlertResponse]:
    business, _, _ = ctx
    return AlertService(db).evaluate(business, from_date, to_date)
