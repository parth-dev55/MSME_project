from decimal import Decimal, ROUND_HALF_UP
import hashlib
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PagedResponse(BaseModel, Generic[T]):
    items: list[T]
    page: int
    size: int
    total_elements: int
    total_pages: int


def scale_money(value: Decimal | int | float | str | None) -> Decimal:
    if value is None:
        return Decimal("0.00")
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def safe_pct_change(current: Decimal, previous: Decimal) -> Decimal | None:
    if previous == Decimal("0") or previous == Decimal("0.00"):
        return None
    return ((current - previous) * Decimal("100") / previous).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )


def sha256_hex(data: bytes | str) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()
