from collections import defaultdict
from decimal import Decimal
import uuid

import pandas as pd
from sqlalchemy.orm import Session

from app.repositories.financial_repository import FinancialRepository


MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _month_iter(start_ym: tuple[int, int], end_ym: tuple[int, int]):
    y, m = start_ym
    while (y, m) <= end_ym:
        yield y, m
        if m == 12:
            y += 1
            m = 1
        else:
            m += 1


def load_monthly_revenue_dataframe(db: Session, business_id: uuid.UUID) -> pd.DataFrame:
    """Aggregate persisted IN/OUT transactions into an ordered monthly DataFrame."""
    txs = FinancialRepository(db).list_transactions(business_id)
    if not txs:
        return pd.DataFrame(columns=["year", "month", "month_key", "month_label", "revenue", "expenses"])

    inflows: dict[tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0.00"))
    outflows: dict[tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0.00"))
    for tx in txs:
        ym = (tx.transaction_date.year, tx.transaction_date.month)
        if tx.direction == "IN":
            inflows[ym] += Decimal(tx.amount)
        else:
            outflows[ym] += Decimal(tx.amount)

    all_keys = sorted(set(inflows.keys()) | set(outflows.keys()))
    rows = []
    for y, m in _month_iter(all_keys[0], all_keys[-1]):
        rev = float(inflows.get((y, m), Decimal("0.00")))
        exp = float(outflows.get((y, m), Decimal("0.00")))
        rows.append({
            "year": y,
            "month": m,
            "month_key": f"{y:04d}-{m:02d}",
            "month_label": f"{MONTH_ABBR[m]} {y}",
            "revenue": rev,
            "expenses": exp,
        })

    return pd.DataFrame(rows)
