import math
import uuid
from sqlalchemy.orm import Session

from app.models.business import Business
from app.repositories.business_repository import BusinessRepository
from app.schemas.business import BusinessResponse, CreateBusinessRequest, UpdateBusinessRequest
from app.seed.demo_data import reload_demo_dataset
from app.utils.exceptions import ForbiddenError, NotFoundError
from app.utils.response import PagedResponse


class BusinessService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = BusinessRepository(db)

    def create_business(self, user_id: uuid.UUID, req: CreateBusinessRequest) -> BusinessResponse:
        business = Business(
            name=req.name.strip(),
            industry=req.industry.strip(),
            business_type=req.business_type.strip(),
            currency=(req.currency or "INR").strip().upper(),
            financial_year_start=req.financial_year_start,
            is_demo=False,
        )
        self.repo.create_business(business, user_id)
        self.db.commit()
        return BusinessResponse.model_validate(business)

    def list_businesses(self, user_id: uuid.UUID, page: int, size: int) -> PagedResponse[BusinessResponse]:
        items, total = self.repo.list_for_user(user_id, page, size)
        total_pages = math.ceil(total / size) if size > 0 else 0
        return PagedResponse(
            items=[BusinessResponse.model_validate(b) for b in items],
            page=page,
            size=size,
            total_elements=total,
            total_pages=total_pages,
        )

    def get_business(self, business_id: uuid.UUID, user_id: uuid.UUID) -> BusinessResponse:
        business = self._require_member(business_id, user_id)
        return BusinessResponse.model_validate(business)

    def update_business(
        self,
        business_id: uuid.UUID,
        user_id: uuid.UUID,
        req: UpdateBusinessRequest,
    ) -> BusinessResponse:
        business = self._require_owner(business_id, user_id)
        if req.name is not None:
            business.name = req.name.strip()
        if req.industry is not None:
            business.industry = req.industry.strip()
        if req.business_type is not None:
            business.business_type = req.business_type.strip()
        if req.currency is not None:
            business.currency = req.currency.strip().upper()
        if req.financial_year_start is not None:
            business.financial_year_start = req.financial_year_start
        self.db.commit()
        self.db.refresh(business)
        return BusinessResponse.model_validate(business)

    def load_demo_data(self, business_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        business = self._require_member(business_id, user_id)
        reload_demo_dataset(self.db, business)
        return {"status": "loaded", "businessId": str(business.id), "isSyntheticDemo": True}

    def _require_member(self, business_id: uuid.UUID, user_id: uuid.UUID) -> Business:
        business = self.repo.get_business(business_id)
        if business is None:
            raise NotFoundError(f"Business {business_id} was not found.")
        if self.repo.get_membership(business_id, user_id) is None:
            raise ForbiddenError("You do not have access to this business.")
        return business

    def _require_owner(self, business_id: uuid.UUID, user_id: uuid.UUID) -> Business:
        business = self.repo.get_business(business_id)
        if business is None:
            raise NotFoundError(f"Business {business_id} was not found.")
        membership = self.repo.get_membership(business_id, user_id)
        if membership is None or membership.role != "OWNER":
            raise ForbiddenError("Owner role required to update this business.")
        return business
