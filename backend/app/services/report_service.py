from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.models.business import Business
from app.schemas.report import FinancialHealthReportResponse
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.assessment_service import AssessmentService
from app.services.forecast_service import ForecastService
from app.services.recommendation_service import RecommendationService


class ReportService:
    def __init__(self, db: Session) -> None:
        self.analytics = AnalyticsService(db)
        self.assessment = AssessmentService(db)
        self.alerts = AlertService(db)
        self.forecast = ForecastService(db)
        self.recommendations = RecommendationService(db)

    def build_report(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> FinancialHealthReportResponse:
        rev = self.analytics.get_revenue_analytics(business, from_date, to_date)
        wc = self.analytics.get_working_capital(business, to_date)
        readiness = self.assessment.compute(business, from_date, to_date)
        alerts = self.alerts.evaluate(business, from_date, to_date)
        forecast = self.forecast.get_revenue_forecast(business, 3)
        recs = self.recommendations.get_recommendations(business, from_date, to_date)

        return FinancialHealthReportResponse(
            business_id=business.id,
            business_name=business.name,
            industry=business.industry,
            currency=business.currency,
            is_synthetic_demo=business.is_demo,
            period_start=rev.period_start,
            period_end=rev.period_end,
            generated_at=datetime.now(timezone.utc),
            disclaimer=(
                "Indicative MSME Pulse prototype financial-health summary. "
                "Not an audited balance sheet, official credit score, or loan approval."
            ),
            summary_kpis={
                "totalRevenue": rev.total_revenue,
                "totalExpenses": rev.total_expenses,
                "netCashMovement": rev.net_cash_movement,
                "outstandingReceivables": wc.receivables_outstanding,
                "overdueReceivables": wc.overdue_receivables,
                "inventoryValue": wc.inventory_value,
                "operatingWorkingCapitalProxy": wc.operating_working_capital_proxy,
                "pendingInvoiceCount": wc.pending_invoice_count,
            },
            readiness=readiness,
            alerts=alerts,
            forecast=forecast,
            recommendations=recs.items,
        )
