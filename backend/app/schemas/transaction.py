from datetime import date, datetime
from decimal import Decimal
import uuid

from app.schemas import CamelModel
from app.utils.exceptions import ValidationDetail


class TransactionResponse(CamelModel):
    id: uuid.UUID
    transaction_date: date
    description: str
    amount: Decimal
    direction: str
    category: str
    counterparty: str | None = None
    is_synthetic: bool


class CsvImportResponse(CamelModel):
    import_id: uuid.UUID
    import_type: str
    file_name: str
    status: str
    total_rows: int
    valid_rows: int
    error_rows: int
    net_value_impact: Decimal
    errors: list[ValidationDetail]
    created_at: datetime
