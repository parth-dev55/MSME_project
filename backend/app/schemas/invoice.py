from datetime import date
from decimal import Decimal
import uuid

from app.schemas import CamelModel


class InvoiceResponse(CamelModel):
    id: uuid.UUID
    invoice_number: str
    customer_name: str
    invoice_date: date
    due_date: date | None
    amount: Decimal
    paid_amount: Decimal
    unpaid_balance: Decimal
    payment_date: date | None
    status: str
    is_synthetic: bool
