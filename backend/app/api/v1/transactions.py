import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.repositories.financial_repository import FinancialRepository
from app.schemas.transaction import TransactionResponse
from app.utils.response import PagedResponse

router = APIRouter(tags=["transactions"])


@router.get("/businesses/{business_id}/transactions", response_model=PagedResponse[TransactionResponse])
def list_transactions(
    direction: str | None = Query(default=None, pattern="^(IN|OUT)$"),
    page: int = Query(default=0, ge=0),
    size: int = Query(default=25, ge=1, le=100),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> PagedResponse[TransactionResponse]:
    business, _, _ = ctx
    items, total = FinancialRepository(db).list_transactions_paged(
        business.id, direction, page, size
    )
    total_pages = math.ceil(total / size) if size > 0 else 0
    return PagedResponse(
        items=[TransactionResponse.model_validate(tx) for tx in items],
        page=page,
        size=size,
        total_elements=total,
        total_pages=total_pages,
    )
