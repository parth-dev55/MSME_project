from datetime import date
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.assessment import ReadinessAssessmentResponse
from app.services.assessment_service import AssessmentService
from app.utils.response import PagedResponse

router = APIRouter(tags=["assessment"])


@router.post("/businesses/{business_id}/assessments", response_model=ReadinessAssessmentResponse, status_code=status.HTTP_201_CREATED)
def generate_assessment(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> ReadinessAssessmentResponse:
    business, _, _ = ctx
    return AssessmentService(db).generate_and_save(business, from_date, to_date)


@router.get("/businesses/{business_id}/assessments/latest", response_model=ReadinessAssessmentResponse)
def latest_assessment(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> ReadinessAssessmentResponse:
    business, _, _ = ctx
    return AssessmentService(db).compute(business, from_date, to_date)


@router.get("/businesses/{business_id}/assessments", response_model=PagedResponse[ReadinessAssessmentResponse])
def list_assessments(
    page: int = Query(default=0, ge=0),
    size: int = Query(default=10, ge=1, le=50),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> PagedResponse[ReadinessAssessmentResponse]:
    business, _, _ = ctx
    return AssessmentService(db).list_history(business, page, size)
