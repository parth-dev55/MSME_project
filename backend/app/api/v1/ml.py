from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.ml.schemas.forecast_ml import BusinessMlEvaluationResponse
from app.ml.services.ml_forecast_service import MlForecastService
from app.schemas.forecast import RevenueForecastResponse

router = APIRouter(tags=["ml"])


@router.post("/businesses/{business_id}/ml/forecast/train", response_model=RevenueForecastResponse)
def retrain_revenue_forecast(
    horizon_months: int = Query(default=3, alias="horizonMonths", ge=1, le=12),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> RevenueForecastResponse:
    business, _, _ = ctx
    return MlForecastService(db).get_forecast(
        business,
        horizon_months=horizon_months,
        force_retrain=True,
    )


@router.get("/businesses/{business_id}/ml/evaluation", response_model=BusinessMlEvaluationResponse)
def get_ml_evaluation(
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> BusinessMlEvaluationResponse:
    business, _, _ = ctx
    return MlForecastService(db).get_evaluation_summary(business)
