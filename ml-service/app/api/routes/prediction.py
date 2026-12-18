from fastapi import APIRouter, HTTPException, status

from app.schemas.prediction import RiskSignalRequest, RiskSignalResponse

router = APIRouter(prefix="/api/v1/predict", tags=["prediction"])


@router.post("/risk-signals", response_model=RiskSignalResponse, status_code=status.HTTP_501_NOT_IMPLEMENTED)
def predict_risk_signals(_request: RiskSignalRequest) -> RiskSignalResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Risk prediction endpoint is scaffolded and pending Phase 5 implementation.",
    )
