from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.repositories.financial_repository import FinancialRepository
from app.schemas.inventory import InventoryItemResponse

router = APIRouter(tags=["inventory"])


@router.get("/businesses/{business_id}/inventory", response_model=list[InventoryItemResponse])
def list_latest_inventory(
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> list[InventoryItemResponse]:
    business, _, _ = ctx
    items = FinancialRepository(db).list_latest_inventory(business.id)
    return [InventoryItemResponse.model_validate(item) for item in items]
