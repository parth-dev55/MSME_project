from datetime import date
from decimal import Decimal

from app.schemas.dashboard import MonthlyCashPointDto
from app.services.assessment_service import evaluate_readiness_rules


def test_missing_debt_service_marked_not_available() -> None:
    series = [
        MonthlyCashPointDto(
            month_key="2026-11",
            month_label="Nov",
            revenue=Decimal("440000"),
            expenses=Decimal("285000"),
            net_cash_movement=Decimal("155000"),
            cumulative_net_cash=Decimal("155000"),
        ),
        MonthlyCashPointDto(
            month_key="2026-12",
            month_label="Dec",
            revenue=Decimal("495000"),
            expenses=Decimal("297000"),
            net_cash_movement=Decimal("198000"),
            cumulative_net_cash=Decimal("353000"),
        ),
    ]
    res = evaluate_readiness_rules(
        monthly_series=series,
        total_revenue=Decimal("935000"),
        receivables=Decimal("425000"),
        overdue_receivables=Decimal("155000"),
        pending_invoice_count=12,
        working_capital_proxy=Decimal("1240000"),
        inventory_available=True,
        debt_service_available=False,
        period_start=date(2026, 11, 1),
        period_end=date(2026, 12, 31),
    )

    assert res.data_completeness == 88
    debt = [f for f in res.factors if f.name == "DEBT_SERVICING"][0]
    assert debt.status == "NOT_AVAILABLE"
    assert debt.score is None
