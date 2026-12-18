from datetime import date
from decimal import Decimal
import uuid

from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.scenario import Scenario
from app.repositories.financial_repository import FinancialRepository
from app.schemas.simulation import (
    SimulationDelta,
    SimulationMetricsSnapshot,
    SimulationRequest,
    SimulationResponse,
)
from app.services.analytics_service import AnalyticsService
from app.services.assessment_service import AssessmentService
from app.utils.exceptions import ForbiddenError, NotFoundError
from app.utils.response import scale_money


class SimulationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics = AnalyticsService(db)
        self.assessment = AssessmentService(db)
        self.repo = FinancialRepository(db)

    def run_simulation(
        self,
        business: Business,
        req: SimulationRequest,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> SimulationResponse:
        rev = self.analytics.get_revenue_analytics(business, from_date, to_date)
        wc = self.analytics.get_working_capital(business, to_date)
        readiness = self.assessment.compute(business, from_date, to_date)

        base_rev = rev.total_revenue
        base_exp = rev.total_expenses
        base_net = rev.net_cash_movement
        base_rec = wc.receivables_outstanding
        base_inv = wc.inventory_value
        base_wc = wc.operating_working_capital_proxy
        base_score = readiness.score

        baseline = SimulationMetricsSnapshot(
            revenue=base_rev,
            expenses=base_exp,
            net_cash_movement=base_net,
            outstanding_receivables=base_rec,
            inventory_value=base_inv,
            working_capital_proxy=base_wc,
            estimated_readiness_score=base_score,
        )

        # Apply what-if percentage changes to copies only (never alters historical records)
        rev_factor = Decimal("1") + (req.revenue_change_percent / Decimal("100"))
        exp_factor = Decimal("1") + (req.expense_change_percent / Decimal("100"))
        # Positive collection improvement reduces outstanding receivables and releases cash
        rec_factor = max(Decimal("0"), Decimal("1") - (req.collection_improvement_percent / Decimal("100")))
        inv_factor = max(Decimal("0"), Decimal("1") + (req.inventory_change_percent / Decimal("100")))

        sim_rev = scale_money(base_rev * rev_factor)
        sim_exp = scale_money(base_exp * exp_factor)
        sim_rec = scale_money(base_rec * rec_factor)
        sim_inv = scale_money(base_inv * inv_factor)
        released_receivables = scale_money(base_rec - sim_rec)
        sim_net = scale_money((sim_rev - sim_exp) + released_receivables)
        sim_wc = scale_money(sim_rec + sim_inv - wc.payables_value)

        score_shift = 0
        if base_score is not None:
            if sim_net > base_net:
                score_shift += 4
            elif sim_net < base_net:
                score_shift -= 4
            if released_receivables > Decimal("0"):
                score_shift += 3
            elif released_receivables < Decimal("0"):
                score_shift -= 3
            sim_score = max(0, min(100, base_score + score_shift))
        else:
            sim_score = None

        scenario = SimulationMetricsSnapshot(
            revenue=sim_rev,
            expenses=sim_exp,
            net_cash_movement=sim_net,
            outstanding_receivables=sim_rec,
            inventory_value=sim_inv,
            working_capital_proxy=sim_wc,
            estimated_readiness_score=sim_score,
        )

        delta = SimulationDelta(
            revenue_delta=scale_money(sim_rev - base_rev),
            expense_delta=scale_money(sim_exp - base_exp),
            net_cash_delta=scale_money(sim_net - base_net),
            receivables_delta=scale_money(sim_rec - base_rec),
            working_capital_delta=scale_money(sim_wc - base_wc),
            score_delta=(sim_score - base_score) if (sim_score is not None and base_score is not None) else 0,
        )

        notes = [
            "Simulated scenario values are non-destructive and do not modify historical ledger or invoice records.",
            f"Collection improvement released ₹{int(released_receivables):,} into simulated net cash movement."
            if released_receivables >= Decimal("0")
            else f"Collection delay tied up an additional ₹{int(abs(released_receivables)):,} in receivables.",
        ]

        entity = Scenario(
            business_id=business.id,
            assumption_json=req.model_dump_json(by_alias=True),
            baseline_json=baseline.model_dump_json(by_alias=True),
            scenario_result_json=scenario.model_dump_json(by_alias=True),
        )
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)

        return SimulationResponse(
            id=entity.id,
            business_id=business.id,
            is_simulated=True,
            assumptions=req,
            baseline=baseline,
            scenario=scenario,
            delta=delta,
            notes=notes,
            created_at=entity.created_at,
        )

    def get_scenario(self, business: Business, scenario_id: uuid.UUID) -> SimulationResponse:
        entity = self.repo.get_scenario(scenario_id)
        if entity is None:
            raise NotFoundError(f"Scenario {scenario_id} not found.")
        if entity.business_id != business.id:
            raise ForbiddenError("Scenario does not belong to this business.")

        req = SimulationRequest.model_validate_json(entity.assumption_json)
        baseline = SimulationMetricsSnapshot.model_validate_json(entity.baseline_json)
        scenario = SimulationMetricsSnapshot.model_validate_json(entity.scenario_result_json)
        delta = SimulationDelta(
            revenue_delta=scale_money(scenario.revenue - baseline.revenue),
            expense_delta=scale_money(scenario.expenses - baseline.expenses),
            net_cash_delta=scale_money(scenario.net_cash_movement - baseline.net_cash_movement),
            receivables_delta=scale_money(scenario.outstanding_receivables - baseline.outstanding_receivables),
            working_capital_delta=scale_money(scenario.working_capital_proxy - baseline.working_capital_proxy),
            score_delta=(
                (scenario.estimated_readiness_score - baseline.estimated_readiness_score)
                if (scenario.estimated_readiness_score is not None and baseline.estimated_readiness_score is not None)
                else 0
            ),
        )
        return SimulationResponse(
            id=entity.id,
            business_id=business.id,
            is_simulated=True,
            assumptions=req,
            baseline=baseline,
            scenario=scenario,
            delta=delta,
            notes=["Loaded saved non-destructive what-if scenario."],
            created_at=entity.created_at,
        )
