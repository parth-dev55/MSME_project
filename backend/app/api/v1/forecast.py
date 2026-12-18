from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.forecast import RevenueForecastResponse
from app.services.forecast_service import ForecastService

router = APIRouter(tags=["forecast"])


@router.get("/businesses/{business_id}/forecast/revenue", response_model=RevenueForecastResponse)
def revenue_forecast(
    horizon_months: int = Query(default=3, alias="horizonMonths", ge=1, le=12),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> RevenueForecastResponse:
    business, _, _ = ctx
    return ForecastService(db).get_revenue_forecast(business, horizon_months)
