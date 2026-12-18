from datetime import date, datetime
from decimal import Decimal
import uuid

from app.schemas import CamelModel
from app.schemas.alert import RiskAlertResponse
from app.schemas.assessment import ReadinessAssessmentResponse


class MonthlyCashPointDto(CamelModel):
    month_key: str
    month_label: str
    revenue: Decimal
    expenses: Decimal
    net_cash_movement: Decimal
    cumulative_net_cash: Decimal


class CategoryBreakdownDto(CamelModel):
    category: str
    amount: Decimal
    share_percent: Decimal


class CounterpartySummaryDto(CamelModel):
    counterparty: str
    total_amount: Decimal
    transaction_count: int


class RevenueAnalyticsResponse(CamelModel):
    period_start: date
    period_end: date
    currency: str
    is_synthetic_demo: bool
    total_revenue: Decimal
    total_expenses: Decimal
    net_cash_movement: Decimal
    expense_to_revenue_percent: Decimal | None
    revenue_mom_percent: Decimal | None
    expense_mom_percent: Decimal | None
    monthly_series: list[MonthlyCashPointDto]
    revenue_by_category: list[CategoryBreakdownDto]
    expense_by_category: list[CategoryBreakdownDto]
    methodology_note: str


class CashFlowAnalyticsResponse(CamelModel):
    period_start: date
    period_end: date
    currency: str
    is_synthetic_demo: bool
    total_inflows: Decimal
    total_outflows: Decimal
    net_cash_movement: Decimal
    positive_cash_months: int
    total_months: int
    average_monthly_inflow: Decimal
    average_monthly_outflow: Decimal
    monthly_cash_flow: list[MonthlyCashPointDto]
    top_inflow_counterparties: list[CounterpartySummaryDto]
    top_outflow_counterparties: list[CounterpartySummaryDto]
    methodology_note: str


class AgingBucketDto(CamelModel):
    bucket: str
    count: int
    amount: Decimal


class PendingInvoiceDto(CamelModel):
    invoice_number: str
    customer_name: str
    invoice_date: date
    due_date: date | None
    amount: Decimal
    paid_amount: Decimal
    balance_due: Decimal
    status: str
    days_overdue: int


class WorkingCapitalInventoryDto(CamelModel):
    sku: str
    product_name: str
    quantity: int
    unit_cost: Decimal
    total_value: Decimal
    snapshot_date: date


class WorkingCapitalResponse(CamelModel):
    as_of_date: date
    currency: str
    is_synthetic_demo: bool
    receivables_outstanding: Decimal
    pending_invoice_count: int
    overdue_receivables: Decimal
    overdue_invoice_count: int
    inventory_value: Decimal
    inventory_available: bool
    payables_value: Decimal
    payables_available: bool
    operating_working_capital_proxy: Decimal
    dso_days: Decimal | None
    dscr: Decimal | None
    aging_buckets: list[AgingBucketDto]
    pending_invoices: list[PendingInvoiceDto]
    inventory_items: list[WorkingCapitalInventoryDto]
    limitations: list[str]


class DashboardResponse(CamelModel):
    business_id: uuid.UUID
    business_name: str
    industry: str
    currency: str
    is_synthetic_demo: bool
    period_start: date
    period_end: date
    last_updated: datetime
    total_revenue: Decimal
    revenue_mom_percent: Decimal | None
    total_expenses: Decimal
    expense_mom_percent: Decimal | None
    net_cash_movement: Decimal
    outstanding_receivables: Decimal
    pending_invoice_count: int
    working_capital_proxy: Decimal
    monthly_series: list[MonthlyCashPointDto]
    readiness: ReadinessAssessmentResponse
    alerts: list[RiskAlertResponse]
