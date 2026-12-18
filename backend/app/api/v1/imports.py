import uuid
from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import CurrentUserContext, get_current_user, require_business_member
from app.repositories.business_repository import BusinessRepository
from app.schemas.transaction import CsvImportResponse
from app.services.ingestion_service import IngestionService
from app.utils.exceptions import ValidationDetail
from app.utils.response import PagedResponse

router = APIRouter(tags=["imports"])


@router.post("/businesses/{business_id}/imports/transactions", response_model=CsvImportResponse)
async def upload_transactions(
    file: UploadFile = File(...),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> CsvImportResponse:
    business, _, _ = ctx
    raw = await file.read()
    return IngestionService(db).ingest_csv(business.id, "TRANSACTIONS", file.filename, raw)


@router.post("/businesses/{business_id}/imports/invoices", response_model=CsvImportResponse)
async def upload_invoices(
    file: UploadFile = File(...),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> CsvImportResponse:
    business, _, _ = ctx
    raw = await file.read()
    return IngestionService(db).ingest_csv(business.id, "INVOICES", file.filename, raw)


@router.post("/businesses/{business_id}/imports/inventory", response_model=CsvImportResponse)
async def upload_inventory(
    file: UploadFile = File(...),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> CsvImportResponse:
    business, _, _ = ctx
    raw = await file.read()
    return IngestionService(db).ingest_csv(business.id, "INVENTORY", file.filename, raw)


@router.get("/businesses/{business_id}/imports", response_model=PagedResponse[CsvImportResponse])
def list_imports(
    page: int = Query(default=0, ge=0),
    size: int = Query(default=10, ge=1, le=100),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> PagedResponse[CsvImportResponse]:
    business, _, _ = ctx
    return IngestionService(db).list_imports(business.id, page, size)


@router.get("/imports/{import_id}/errors", response_model=list[ValidationDetail])
def get_import_errors(
    import_id: uuid.UUID,
    current_user: CurrentUserContext = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ValidationDetail]:
    biz_repo = BusinessRepository(db)
    return IngestionService(db).get_import_errors(
        import_id,
        biz_repo.get_membership,
        current_user.user_id,
    )
