from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.business import Business
from app.schemas.alert import RiskAlertResponse
from app.schemas.dashboard import CounterpartySummaryDto, MonthlyCashPointDto
from app.services.analytics_service import AnalyticsService
from app.services.assessment_service import AssessmentService


def evaluate_alert_rules(
    monthly_series: list[MonthlyCashPointDto],
    total_revenue: Decimal,
    receivables: Decimal,
    overdue_receivables: Decimal,
    pending_invoice_count: int,
    inventory_value: Decimal,
    top_inflows: list[CounterpartySummaryDto],
    data_completeness: int,
    period_label: str,
) -> list[RiskAlertResponse]:
    alerts: list[RiskAlertResponse] = []

    # 1. Overdue receivables share
    if receivables > Decimal("0"):
        overdue_pct = (overdue_receivables * Decimal("100") / receivables).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
        if overdue_pct >= Decimal("45.0"):
            alerts.append(RiskAlertResponse(
                id="OVERDUE_RECEIVABLES_HIGH",
                alert_type="OVERDUE_RECEIVABLES",
                severity="CRITICAL",
                metric_name="Overdue Receivables Share",
                observed_value=f"{overdue_pct}% overdue (₹{int(overdue_receivables):,})",
                threshold_value="25% ceiling",
                reporting_period=period_label,
                explanation="A large share of unpaid invoices is past due date, tying up cash.",
                suggested_action="Prioritize collections on oldest overdue invoices before expanding credit terms.",
                limitations="Evaluated from uploaded/demo invoice due dates.",
            ))
        elif overdue_pct >= Decimal("20.0") or pending_invoice_count >= 10:
            alerts.append(RiskAlertResponse(
                id="PENDING_RECEIVABLES_WATCH",
                alert_type="OVERDUE_RECEIVABLES",
                severity="WARNING",
                metric_name="Outstanding Receivables",
                observed_value=f"₹{int(receivables):,} ({pending_invoice_count} invoices)",
                threshold_value="₹3,00,000 target ceiling",
                reporting_period=period_label,
                explanation=f"{overdue_pct}% of outstanding receivables are past due date.",
                suggested_action="Follow up on overdue invoices to release cash faster.",
                limitations="Evaluated from invoice status and due dates.",
            ))

    # 2. Multi-period negative cash movement
    neg_months = sum(1 for m in monthly_series if m.net_cash_movement < Decimal("0"))
    if neg_months >= 2:
        alerts.append(RiskAlertResponse(
            id="CASH_OUTFLOW_PRESSURE",
            alert_type="NEGATIVE_CASH_MOVEMENT",
            severity="WARNING",
            metric_name="Negative Net Cash Months",
            observed_value=f"{neg_months} of {len(monthly_series)} months",
            threshold_value="<= 1 month",
            reporting_period=period_label,
            explanation="Outgoing cash exceeded incoming cash across multiple periods.",
            suggested_action="Review raw-material scheduling and accelerate buyer collections.",
            limitations="Net cash movement is not accounting profit.",
        ))

    # 3. Revenue decline
    if len(monthly_series) >= 2:
        latest = monthly_series[-1].revenue
        prev = monthly_series[-2].revenue
        if prev > Decimal("0"):
            change_pct = ((latest - prev) * Decimal("100") / prev).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )
            if change_pct <= Decimal("-10.0"):
                alerts.append(RiskAlertResponse(
                    id="REVENUE_DECLINE",
                    alert_type="REVENUE_DECLINE",
                    severity="WARNING",
                    metric_name="Month-over-Month Inflows",
                    observed_value=f"{change_pct}%",
                    threshold_value="-10.0% threshold",
                    reporting_period=period_label,
                    explanation="Latest monthly inflows declined beyond the 10% early-warning threshold.",
                    suggested_action="Verify delayed customer receipts or seasonal order shifts.",
                    limitations="Single-month decline may reflect collection timing rather than lost orders.",
                ))

    # 4. Customer concentration
    if total_revenue > Decimal("0") and top_inflows:
        top = top_inflows[0]
        share = (top.total_amount * Decimal("100") / total_revenue).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
        if share >= Decimal("40.0"):
            alerts.append(RiskAlertResponse(
                id="CUSTOMER_CONCENTRATION",
                alert_type="CUSTOMER_CONCENTRATION",
                severity="INFO",
                metric_name="Top Customer Inflow Share",
                observed_value=f"{share}% ({top.counterparty})",
                threshold_value="40% diversification guideline",
                reporting_period=period_label,
                explanation="A significant share of cash inflows comes from a single buyer counterparty.",
                suggested_action="Gradually diversify mid-tier customer orders to reduce single-buyer dependency.",
                limitations="Depends on counterparty tagging in uploaded transactions.",
            ))

    # 5. High inventory relative to monthly sales
    if monthly_series and inventory_value > Decimal("0"):
        avg_monthly_sales = total_revenue / Decimal(max(1, len(monthly_series)))
        if avg_monthly_sales > Decimal("0") and inventory_value > avg_monthly_sales * Decimal("2.5"):
            alerts.append(RiskAlertResponse(
                id="HIGH_INVENTORY_BUFFER",
                alert_type="INVENTORY_HOLDING",
                severity="INFO",
                metric_name="Inventory-to-Monthly-Sales Ratio",
                observed_value=f"{(inventory_value / avg_monthly_sales).quantize(Decimal('0.1'))}x",
                threshold_value="2.5x guideline",
                reporting_period=period_label,
                explanation="Inventory holding value exceeds 2.5 months of average inflows.",
                suggested_action="Review slow-moving SKUs to free up tied working capital.",
                limitations="Assumes latest inventory snapshot quantities and unit costs are current.",
            ))

    # 6. Data completeness notice
    if data_completeness < 100:
        alerts.append(RiskAlertResponse(
            id="DATA_COMPLETENESS_NOTICE",
            alert_type="DATA_COMPLETENESS",
            severity="INFO",
            metric_name="Data Completeness",
            observed_value=f"{data_completeness}% complete",
            threshold_value="100% for DSCR & payables",
            reporting_period=period_label,
            explanation="Debt-service repayment schedules and supplier payables were not provided.",
            suggested_action="Upload repayment schedules when available to unlock DSCR scoring.",
            limitations="Missing dimensions are marked NOT_AVAILABLE and not penalized.",
        ))

    return alerts


class AlertService:
    def __init__(self, db: Session) -> None:
        self.analytics = AnalyticsService(db)
        self.assessment = AssessmentService(db)

    def evaluate(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> list[RiskAlertResponse]:
        rev = self.analytics.get_revenue_analytics(business, from_date, to_date)
        cf = self.analytics.get_cash_flow_analytics(business, from_date, to_date)
        wc = self.analytics.get_working_capital(business, to_date)
        readiness = self.assessment.compute(business, from_date, to_date)

        period_label = f"{rev.period_start.isoformat()} to {rev.period_end.isoformat()}"
        return evaluate_alert_rules(
            monthly_series=rev.monthly_series,
            total_revenue=rev.total_revenue,
            receivables=wc.receivables_outstanding,
            overdue_receivables=wc.overdue_receivables,
            pending_invoice_count=wc.pending_invoice_count,
            inventory_value=wc.inventory_value,
            top_inflows=cf.top_inflow_counterparties,
            data_completeness=readiness.data_completeness,
            period_label=period_label,
        )
