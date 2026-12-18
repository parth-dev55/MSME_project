from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.report import RecommendationsResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter(tags=["recommendations"])


@router.get("/businesses/{business_id}/recommendations", response_model=RecommendationsResponse)
def list_recommendations(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> RecommendationsResponse:
    business, _, _ = ctx
    return RecommendationService(db).get_recommendations(business, from_date, to_date)
