from decimal import Decimal

from app.schemas.dashboard import CounterpartySummaryDto, MonthlyCashPointDto
from app.services.alert_service import evaluate_alert_rules


def test_detects_overdue_receivables_and_negative_cash_alerts() -> None:
    series = [
        MonthlyCashPointDto(
            month_key="2026-10",
            month_label="Oct",
            revenue=Decimal("300000"),
            expenses=Decimal("340000"),
            net_cash_movement=Decimal("-40000"),
            cumulative_net_cash=Decimal("-40000"),
        ),
        MonthlyCashPointDto(
            month_key="2026-11",
            month_label="Nov",
            revenue=Decimal("260000"),
            expenses=Decimal("310000"),
            net_cash_movement=Decimal("-50000"),
            cumulative_net_cash=Decimal("-90000"),
        ),
    ]
    alerts = evaluate_alert_rules(
        monthly_series=series,
        total_revenue=Decimal("560000"),
        receivables=Decimal("500000"),
        overdue_receivables=Decimal("300000"),
        pending_invoice_count=10,
        inventory_value=Decimal("100000"),
        top_inflows=[CounterpartySummaryDto(counterparty="Buyer A", total_amount=Decimal("300000"), transaction_count=2)],
        data_completeness=88,
        period_label="2026-10-01 to 2026-11-30",
    )

    alert_types = {a.alert_type for a in alerts}
    assert "OVERDUE_RECEIVABLES" in alert_types
    assert "NEGATIVE_CASH_MOVEMENT" in alert_types
    assert "REVENUE_DECLINE" in alert_types
