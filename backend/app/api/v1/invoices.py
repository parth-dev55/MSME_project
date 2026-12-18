import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.repositories.financial_repository import FinancialRepository
from app.schemas.invoice import InvoiceResponse
from app.utils.response import PagedResponse

router = APIRouter(tags=["invoices"])


@router.get("/businesses/{business_id}/invoices", response_model=PagedResponse[InvoiceResponse])
def list_invoices(
    page: int = Query(default=0, ge=0),
    size: int = Query(default=25, ge=1, le=100),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> PagedResponse[InvoiceResponse]:
    business, _, _ = ctx
    items, total = FinancialRepository(db).list_invoices_paged(business.id, page, size)
    total_pages = math.ceil(total / size) if size > 0 else 0
    return PagedResponse(
        items=[InvoiceResponse.model_validate(inv) for inv in items],
        page=page,
        size=size,
        total_elements=total,
        total_pages=total_pages,
    )
