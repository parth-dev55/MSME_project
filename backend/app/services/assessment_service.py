from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import math

from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.business import Business
from app.repositories.financial_repository import FinancialRepository
from app.schemas.assessment import FactorScoreDto, ReadinessAssessmentResponse
from app.schemas.dashboard import MonthlyCashPointDto
from app.services.analytics_service import AnalyticsService
from app.utils.response import PagedResponse

ASSESSMENT_VERSION = "MVP_RULES_V1"


def evaluate_readiness_rules(
    monthly_series: list[MonthlyCashPointDto],
    total_revenue: Decimal,
    receivables: Decimal,
    overdue_receivables: Decimal,
    pending_invoice_count: int,
    working_capital_proxy: Decimal,
    inventory_available: bool,
    debt_service_available: bool,
    period_start: date,
    period_end: date,
) -> ReadinessAssessmentResponse:
    factors: list[FactorScoreDto] = []

    # 1. Cash-flow stability (weight 25)
    if not monthly_series:
        factors.append(FactorScoreDto(
            name="CASH_FLOW_STABILITY",
            label="Cash-flow stability",
            weight=25,
            score=None,
            status="NOT_AVAILABLE",
            explanation="No monthly cash movement records available.",
        ))
    else:
        positive = sum(1 for m in monthly_series if m.net_cash_movement > Decimal("0"))
        ratio = positive / len(monthly_series)
        if ratio >= 0.85:
            factors.append(FactorScoreDto(
                name="CASH_FLOW_STABILITY",
                label="Cash-flow stability",
                weight=25,
                score=20,
                status="GOOD",
                explanation=f"Positive net cash movement in {positive} of {len(monthly_series)} observed months.",
            ))
        elif ratio >= 0.50:
            factors.append(FactorScoreDto(
                name="CASH_FLOW_STABILITY",
                label="Cash-flow stability",
                weight=25,
                score=14,
                status="NEEDS_ATTENTION",
                explanation=f"Net cash movement was negative in {len(monthly_series) - positive} observed months.",
            ))
        else:
            factors.append(FactorScoreDto(
                name="CASH_FLOW_STABILITY",
                label="Cash-flow stability",
                weight=25,
                score=8,
                status="CRITICAL",
                explanation="Cash outflows exceeded inflows in most observed months.",
            ))

    # 2. Revenue consistency (weight 20)
    if not monthly_series or total_revenue <= Decimal("0"):
        factors.append(FactorScoreDto(
            name="REVENUE_CONSISTENCY",
            label="Revenue consistency",
            weight=20,
            score=None,
            status="NOT_AVAILABLE",
            explanation="No inflow observations in selected period.",
        ))
    else:
        active_months = sum(1 for m in monthly_series if m.revenue > Decimal("0"))
        if active_months == len(monthly_series):
            factors.append(FactorScoreDto(
                name="REVENUE_CONSISTENCY",
                label="Revenue consistency",
                weight=20,
                score=17,
                status="GOOD",
                explanation=f"Consistent monthly inflow activity across all {len(monthly_series)} months.",
            ))
        else:
            factors.append(FactorScoreDto(
                name="REVENUE_CONSISTENCY",
                label="Revenue consistency",
                weight=20,
                score=11,
                status="NEEDS_ATTENTION",
                explanation=f"Inflows recorded in {active_months} of {len(monthly_series)} months.",
            ))

    # 3. Receivables / payment health (weight 15)
    if pending_invoice_count == 0 and receivables == Decimal("0"):
        factors.append(FactorScoreDto(
            name="RECEIVABLES_HEALTH",
            label="Receivables / payment health",
            weight=15,
            score=13,
            status="GOOD",
            explanation="No unpaid receivables balances outstanding.",
        ))
    else:
        overdue_ratio = (
            (overdue_receivables / receivables).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if receivables > Decimal("0")
            else Decimal("0.00")
        )
        if overdue_ratio > Decimal("0.45"):
            factors.append(FactorScoreDto(
                name="RECEIVABLES_HEALTH",
                label="Receivables / payment health",
                weight=15,
                score=6,
                status="CRITICAL",
                explanation=f"{pending_invoice_count} pending invoices with high overdue share ({int(overdue_ratio * 100)}%).",
            ))
        elif overdue_ratio > Decimal("0.20"):
            factors.append(FactorScoreDto(
                name="RECEIVABLES_HEALTH",
                label="Receivables / payment health",
                weight=15,
                score=9,
                status="NEEDS_ATTENTION",
                explanation=f"{pending_invoice_count} pending invoices totaling ₹{int(receivables):,} require collection follow-up.",
            ))
        else:
            factors.append(FactorScoreDto(
                name="RECEIVABLES_HEALTH",
                label="Receivables / payment health",
                weight=15,
                score=13,
                status="GOOD",
                explanation="Receivables remain largely within due dates.",
            ))

    # 4. Debt-servicing capacity (weight 15) - missing -> NOT_AVAILABLE
    if debt_service_available:
        factors.append(FactorScoreDto(
            name="DEBT_SERVICING",
            label="Debt-servicing capacity",
            weight=15,
            score=12,
            status="GOOD",
            explanation="Debt-service schedule supplied.",
        ))
    else:
        factors.append(FactorScoreDto(
            name="DEBT_SERVICING",
            label="Debt-servicing capacity",
            weight=15,
            score=None,
            status="NOT_AVAILABLE",
            explanation="Scheduled debt-service records were not supplied (marked NOT_AVAILABLE, not penalized).",
        ))

    # 5. Working-capital efficiency (weight 15)
    if not inventory_available and working_capital_proxy == Decimal("0"):
        factors.append(FactorScoreDto(
            name="WORKING_CAPITAL",
            label="Working-capital efficiency",
            weight=15,
            score=None,
            status="NOT_AVAILABLE",
            explanation="Upload invoice and inventory sheets to compute working-capital proxy.",
        ))
    elif working_capital_proxy >= Decimal("500000"):
        factors.append(FactorScoreDto(
            name="WORKING_CAPITAL",
            label="Working-capital efficiency",
            weight=15,
            score=12,
            status="GOOD",
            explanation="Positive operating working-capital proxy supports short-term liquidity.",
        ))
    else:
        factors.append(FactorScoreDto(
            name="WORKING_CAPITAL",
            label="Working-capital efficiency",
            weight=15,
            score=8,
            status="NEEDS_ATTENTION",
            explanation="Working-capital buffer is modest relative to monthly expenses.",
        ))

    # 6. Inventory / payables management (weight 10)
    if inventory_available:
        factors.append(FactorScoreDto(
            name="INVENTORY_PAYABLES",
            label="Inventory / payables management",
            weight=10,
            score=8,
            status="GOOD",
            explanation="Inventory valuation snapshots are current.",
        ))
    else:
        factors.append(FactorScoreDto(
            name="INVENTORY_PAYABLES",
            label="Inventory / payables management",
            weight=10,
            score=None,
            status="NOT_AVAILABLE",
            explanation="No inventory snapshots were uploaded.",
        ))

    available_weight = sum(f.weight for f in factors if f.score is not None)
    earned_score = sum(f.score for f in factors if f.score is not None)
    data_completeness = min(100, available_weight + (3 if inventory_available else 0))

    normalized_score: int | None = None
    if available_weight > 0:
        normalized_score = int(
            (Decimal(earned_score) * Decimal("100") / Decimal(available_weight)).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        )

    if normalized_score is None:
        band, status_label, headline = "INSUFFICIENT_DATA", "Status: Incomplete", "Insufficient Records"
        summary = "Upload transaction or invoice records to generate an indicative readiness profile."
    elif normalized_score >= 75:
        band, status_label, headline = "GOOD", "Status: Good", "Strong Readiness Profile"
        summary = "Healthy operating cash movement supports working-capital stability. Improving receivables collection can strengthen this index further."
    elif normalized_score >= 55:
        band, status_label, headline = "MODERATE", "Status: Moderate", "Receivables & Liquidity Watch"
        summary = "Core sales remain active, while delayed receivables or cash pressure weigh on working-capital liquidity."
    else:
        band, status_label, headline = "NEEDS_ATTENTION", "Status: Attention", "Liquidity Stress Signals"
        summary = "Negative cash movement or overdue receivables indicate immediate working-capital attention."

    limitations = []
    if not debt_service_available:
        limitations.append("No verified debt-repayment schedule was provided (DSCR marked NOT_AVAILABLE).")
    limitations.append("Supplier payables records were not uploaded separately.")
    limitations.append("Indicative prototype assessment only — not an official credit score or loan decision.")

    return ReadinessAssessmentResponse(
        assessment_type="INDICATIVE_READINESS",
        assessment_version=ASSESSMENT_VERSION,
        score=normalized_score,
        band=band,
        status_label=status_label,
        headline=headline,
        summary=summary,
        data_completeness=data_completeness,
        period_start=period_start,
        period_end=period_end,
        created_at=datetime.now(timezone.utc),
        factors=factors,
        limitations=limitations,
    )


class AssessmentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics = AnalyticsService(db)
        self.repo = FinancialRepository(db)

    def compute(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> ReadinessAssessmentResponse:
        rev = self.analytics.get_revenue_analytics(business, from_date, to_date)
        wc = self.analytics.get_working_capital(business, to_date)
        return evaluate_readiness_rules(
            monthly_series=rev.monthly_series,
            total_revenue=rev.total_revenue,
            receivables=wc.receivables_outstanding,
            overdue_receivables=wc.overdue_receivables,
            pending_invoice_count=wc.pending_invoice_count,
            working_capital_proxy=wc.operating_working_capital_proxy,
            inventory_available=wc.inventory_available,
            debt_service_available=wc.dscr is not None,
            period_start=rev.period_start,
            period_end=rev.period_end,
        )

    def generate_and_save(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> ReadinessAssessmentResponse:
        computed = self.compute(business, from_date, to_date)
        entity = Assessment(
            business_id=business.id,
            assessment_version=computed.assessment_version,
            score=computed.score,
            band=computed.band,
            data_completeness=computed.data_completeness,
            period_start=computed.period_start,
            period_end=computed.period_end,
            explanation_json=computed.model_dump_json(by_alias=True),
        )
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        computed.id = entity.id
        return computed

    def list_history(self, business: Business, page: int, size: int) -> PagedResponse[ReadinessAssessmentResponse]:
        items, total = self.repo.list_assessments_paged(business.id, page, size)
        total_pages = math.ceil(total / size) if size > 0 else 0
        parsed = []
        for item in items:
            model = ReadinessAssessmentResponse.model_validate_json(item.explanation_json)
            model.id = item.id
            parsed.append(model)
        return PagedResponse(
            items=parsed,
            page=page,
            size=size,
            total_elements=total,
            total_pages=total_pages,
        )
