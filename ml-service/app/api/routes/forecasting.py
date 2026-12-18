from fastapi import APIRouter, HTTPException, status

from app.schemas.forecast import ForecastRequest, ForecastResponse

router = APIRouter(prefix="/api/v1/forecast", tags=["forecasting"])


@router.post("/revenue", response_model=ForecastResponse, status_code=status.HTTP_501_NOT_IMPLEMENTED)
def forecast_revenue(_request: ForecastRequest) -> ForecastResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Forecasting model endpoint is scaffolded and pending Phase 5 implementation.",
    )
