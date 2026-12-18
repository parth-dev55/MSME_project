from datetime import date
from decimal import Decimal
import uuid

from app.schemas import CamelModel


class InventoryItemResponse(CamelModel):
    id: uuid.UUID
    sku: str
    product_name: str
    quantity: int
    unit_cost: Decimal
    total_value: Decimal
    snapshot_date: date
    is_synthetic: bool
