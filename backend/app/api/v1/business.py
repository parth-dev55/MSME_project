import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import CurrentUserContext, get_current_user
from app.schemas.business import BusinessResponse, CreateBusinessRequest, UpdateBusinessRequest
from app.services.business_service import BusinessService
from app.utils.response import PagedResponse

router = APIRouter(prefix="/businesses", tags=["businesses"])


@router.post("", response_model=BusinessResponse, status_code=status.HTTP_201_CREATED)
def create_business(
    payload: CreateBusinessRequest,
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BusinessResponse:
    return BusinessService(db).create_business(current_user.user_id, payload)


@router.get("", response_model=PagedResponse[BusinessResponse])
def list_businesses(
    page: int = Query(default=0, ge=0),
    size: int = Query(default=20, ge=1, le=100),
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PagedResponse[BusinessResponse]:
    return BusinessService(db).list_businesses(current_user.user_id, page, size)


@router.get("/{business_id}", response_model=BusinessResponse)
def get_business(
    business_id: uuid.UUID,
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BusinessResponse:
    return BusinessService(db).get_business(business_id, current_user.user_id)


@router.patch("/{business_id}", response_model=BusinessResponse)
def update_business(
    business_id: uuid.UUID,
    payload: UpdateBusinessRequest,
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BusinessResponse:
    return BusinessService(db).update_business(business_id, current_user.user_id, payload)


@router.post("/{business_id}/demo-data/load")
def load_demo_data(
    business_id: uuid.UUID,
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    return BusinessService(db).load_demo_data(business_id, current_user.user_id)
