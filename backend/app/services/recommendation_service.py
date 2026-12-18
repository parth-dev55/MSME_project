from datetime import date, datetime, timezone
from decimal import Decimal
import json

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.business import Business
from app.schemas.report import RecommendationItem, RecommendationsResponse
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.assessment_service import AssessmentService


class RecommendationService:
    def __init__(self, db: Session) -> None:
        self.analytics = AnalyticsService(db)
        self.assessment = AssessmentService(db)
        self.alerts = AlertService(db)

    def get_recommendations(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> RecommendationsResponse:
        rev = self.analytics.get_revenue_analytics(business, from_date, to_date)
        wc = self.analytics.get_working_capital(business, to_date)
        readiness = self.assessment.compute(business, from_date, to_date)
        alerts = self.alerts.evaluate(business, from_date, to_date)

        # Deterministic verified-metric recommendations
        items = self._deterministic_recommendations(rev, wc, readiness, alerts)
        ai_enhanced = False
        provider = "DETERMINISTIC_RULES"

        if settings.gemini_api_key.strip():
            phrased = self._try_gemini_wording(business, rev, wc, readiness, items)
            if phrased is not None:
                items = phrased
                ai_enhanced = True
                provider = f"GEMINI ({settings.gemini_model}) + VERIFIED_METRICS"

        return RecommendationsResponse(
            business_id=business.id,
            generated_at=datetime.now(timezone.utc),
            ai_enhanced=ai_enhanced,
            provider=provider,
            items=items,
            limitations=[
                "Recommendations are anchored strictly to verified backend calculations.",
                "Optional LLM phrasing cannot modify financial metrics or guarantee lending eligibility.",
            ],
        )

    def _deterministic_recommendations(self, rev, wc, readiness, alerts) -> list[RecommendationItem]:
        items: list[RecommendationItem] = []

        if wc.overdue_receivables > Decimal("0"):
            items.append(RecommendationItem(
                id="rec-receivables",
                category="RECEIVABLES",
                priority="HIGH",
                title="Accelerate overdue invoice collections",
                rationale=(
                    f"₹{int(wc.overdue_receivables):,} across {wc.overdue_invoice_count} invoices "
                    f"is past due out of ₹{int(wc.receivables_outstanding):,} total pending receivables."
                ),
                suggested_action="Send automated 7-day payment reminders and prioritize top 3 overdue buyers.",
                metric_reference=f"Overdue Receivables: ₹{int(wc.overdue_receivables):,}",
                source="DETERMINISTIC",
            ))

        if rev.expense_to_revenue_percent is not None and rev.expense_to_revenue_percent > Decimal("70"):
            items.append(RecommendationItem(
                id="rec-margin",
                category="COST_EFFICIENCY",
                priority="MEDIUM",
                title="Optimize operating expense ratio",
                rationale=f"Expenses represent {rev.expense_to_revenue_percent}% of inflows in the selected period.",
                suggested_action="Negotiate bulk raw-material supplier terms or batch production runs.",
                metric_reference=f"Expense Ratio: {rev.expense_to_revenue_percent}%",
                source="DETERMINISTIC",
            ))

        if readiness.data_completeness < 100:
            items.append(RecommendationItem(
                id="rec-completeness",
                category="DATA_QUALITY",
                priority="MEDIUM",
                title="Complete missing financial schedules",
                rationale=(
                    f"Current data completeness is {readiness.data_completeness}%. "
                    "Debt-servicing and payable records are currently unavailable."
                ),
                suggested_action="Upload debt-repayment schedules and supplier payables to unlock DSCR and full working-capital ratios.",
                metric_reference=f"Data Completeness: {readiness.data_completeness}%",
                source="DETERMINISTIC",
            ))

        if wc.dso_days is not None and wc.dso_days > Decimal("30"):
            items.append(RecommendationItem(
                id="rec-dso",
                category="LIQUIDITY",
                priority="MEDIUM",
                title="Reduce Days Sales Outstanding (DSO)",
                rationale=f"Estimated DSO is {wc.dso_days} days based on trailing credit sales.",
                suggested_action="Introduce early-settlement discounts (1–2%) for invoices cleared within 15 days.",
                metric_reference=f"Estimated DSO: {wc.dso_days} days",
                source="DETERMINISTIC",
            ))

        if not items:
            items.append(RecommendationItem(
                id="rec-baseline",
                category="HEALTH",
                priority="LOW",
                title="Maintain positive cash movement discipline",
                rationale=f"Net cash movement is ₹{int(rev.net_cash_movement):,} across the selected period.",
                suggested_action="Continue weekly invoice aging reviews and test downside buffers in the What-if Simulator.",
                metric_reference=f"Net Cash Movement: ₹{int(rev.net_cash_movement):,}",
                source="DETERMINISTIC",
            ))

        return items

    def _try_gemini_wording(self, business, rev, wc, readiness, items: list[RecommendationItem]) -> list[RecommendationItem] | None:
        prompt_payload = {
            "business_name": business.name,
            "total_revenue": str(rev.total_revenue),
            "total_expenses": str(rev.total_expenses),
            "net_cash_movement": str(rev.net_cash_movement),
            "outstanding_receivables": str(wc.receivables_outstanding),
            "overdue_receivables": str(wc.overdue_receivables),
            "readiness_score": readiness.score,
            "data_completeness": readiness.data_completeness,
            "draft_titles": [i.title for i in items],
        }
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
        )
        instruction = (
            "Rewrite the suggested_action for each MSME recommendation in plain, encouraging business English "
            "using ONLY the provided verified metrics. Return a JSON array of strings matching draft_titles order. "
            f"Context: {json.dumps(prompt_payload)}"
        )
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.post(
                    url,
                    json={"contents": [{"parts": [{"text": instruction}]}]},
                )
                resp.raise_for_status()
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                rewrites = json.loads(cleaned)
                if isinstance(rewrites, list) and len(rewrites) == len(items):
                    return [
                        item.model_copy(update={"suggested_action": str(rewrites[idx]), "source": "GEMINI_PHRASED"})
                        for idx, item in enumerate(items)
                    ]
        except Exception:
            return None
        return None
