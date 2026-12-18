from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.inventory import InventorySnapshot
from app.models.invoice import Invoice
from app.models.transaction import Transaction
from app.repositories.financial_repository import FinancialRepository
from app.schemas.dashboard import (
    AgingBucketDto,
    CashFlowAnalyticsResponse,
    CategoryBreakdownDto,
    CounterpartySummaryDto,
    MonthlyCashPointDto,
    PendingInvoiceDto,
    RevenueAnalyticsResponse,
    WorkingCapitalInventoryDto,
    WorkingCapitalResponse,
)
from app.utils.response import safe_pct_change, scale_money

DEFAULT_FROM = date(2026, 7, 1)
DEFAULT_TO = date(2026, 12, 31)
DEFAULT_AS_OF = date(2026, 12, 18)

MONTH_ABBR = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _month_iter(start: date, end: date):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        yield y, m
        if m == 12:
            y += 1
            m = 1
        else:
            m += 1


def aggregate_monthly_series(
    transactions: list[Transaction],
    from_date: date,
    to_date: date,
) -> list[MonthlyCashPointDto]:
    buckets: dict[tuple[int, int], list[Decimal]] = {
        (y, m): [Decimal("0.00"), Decimal("0.00")]
        for y, m in _month_iter(from_date, to_date)
    }

    for tx in transactions:
        key = (tx.transaction_date.year, tx.transaction_date.month)
        if key not in buckets:
            buckets[key] = [Decimal("0.00"), Decimal("0.00")]
        if tx.direction == "IN":
            buckets[key][0] += Decimal(tx.amount)
        else:
            buckets[key][1] += Decimal(tx.amount)

    series: list[MonthlyCashPointDto] = []
    cumulative = Decimal("0.00")
    for (y, m) in sorted(buckets.keys()):
        inflow = scale_money(buckets[(y, m)][0])
        outflow = scale_money(buckets[(y, m)][1])
        net = scale_money(inflow - outflow)
        cumulative = scale_money(cumulative + net)
        series.append(MonthlyCashPointDto(
            month_key=f"{y:04d}-{m:02d}",
            month_label=MONTH_ABBR[m],
            revenue=inflow,
            expenses=outflow,
            net_cash_movement=net,
            cumulative_net_cash=cumulative,
        ))
    return series


def breakdown_by_category(transactions: list[Transaction], direction: str) -> list[CategoryBreakdownDto]:
    totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    grand = Decimal("0.00")
    for tx in transactions:
        if tx.direction != direction:
            continue
        cat = (tx.category or "UNCATEGORIZED").strip() or "UNCATEGORIZED"
        amt = Decimal(tx.amount)
        totals[cat] += amt
        grand += amt

    ordered = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    result: list[CategoryBreakdownDto] = []
    for cat, amt in ordered:
        share = (
            (amt * Decimal("100") / grand).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            if grand > Decimal("0")
            else Decimal("0.0")
        )
        result.append(CategoryBreakdownDto(category=cat, amount=scale_money(amt), share_percent=share))
    return result


def top_counterparties(transactions: list[Transaction], direction: str, limit: int = 5) -> list[CounterpartySummaryDto]:
    totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    counts: dict[str, int] = defaultdict(int)
    for tx in transactions:
        if tx.direction != direction:
            continue
        party = (tx.counterparty or "Unspecified Counterparty").strip() or "Unspecified Counterparty"
        totals[party] += Decimal(tx.amount)
        counts[party] += 1

    ordered = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:limit]
    return [
        CounterpartySummaryDto(
            counterparty=party,
            total_amount=scale_money(amt),
            transaction_count=counts[party],
        )
        for party, amt in ordered
    ]


def is_invoice_overdue(inv: Invoice, as_of: date) -> bool:
    if inv.unpaid_balance <= Decimal("0.00"):
        return False
    if inv.due_date is not None:
        return inv.due_date < as_of
    return inv.status == "OVERDUE"


def invoice_days_overdue(inv: Invoice, as_of: date) -> int:
    if inv.due_date is None or inv.due_date >= as_of or inv.unpaid_balance <= Decimal("0.00"):
        return 0
    return (as_of - inv.due_date).days


def compute_dso(receivables: Decimal, credit_sales: Decimal, period_days: int) -> Decimal | None:
    if credit_sales <= Decimal("0") or period_days <= 0:
        return None
    return (receivables * Decimal(period_days) / credit_sales).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.repo = FinancialRepository(db)

    def get_revenue_analytics(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> RevenueAnalyticsResponse:
        start = from_date or DEFAULT_FROM
        end = to_date or DEFAULT_TO
        txs = self.repo.list_transactions(business.id, start, end)

        monthly = aggregate_monthly_series(txs, start, end)
        total_rev = scale_money(sum((m.revenue for m in monthly), Decimal("0.00")))
        total_exp = scale_money(sum((m.expenses for m in monthly), Decimal("0.00")))
        net_cash = scale_money(total_rev - total_exp)

        expense_ratio = (
            (total_exp * Decimal("100") / total_rev).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            if total_rev > Decimal("0")
            else None
        )
        rev_mom = safe_pct_change(monthly[-1].revenue, monthly[-2].revenue) if len(monthly) >= 2 else None
        exp_mom = safe_pct_change(monthly[-1].expenses, monthly[-2].expenses) if len(monthly) >= 2 else None

        return RevenueAnalyticsResponse(
            period_start=start,
            period_end=end,
            currency=business.currency,
            is_synthetic_demo=business.is_demo,
            total_revenue=total_rev,
            total_expenses=total_exp,
            net_cash_movement=net_cash,
            expense_to_revenue_percent=expense_ratio,
            revenue_mom_percent=rev_mom,
            expense_mom_percent=exp_mom,
            monthly_series=monthly,
            revenue_by_category=breakdown_by_category(txs, "IN"),
            expense_by_category=breakdown_by_category(txs, "OUT"),
            methodology_note="Net cash movement equals cash inflows minus outflows for the selected period and is not accounting profit.",
        )

    def get_cash_flow_analytics(
        self,
        business: Business,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> CashFlowAnalyticsResponse:
        start = from_date or DEFAULT_FROM
        end = to_date or DEFAULT_TO
        txs = self.repo.list_transactions(business.id, start, end)
        monthly = aggregate_monthly_series(txs, start, end)

        total_in = scale_money(sum((m.revenue for m in monthly), Decimal("0.00")))
        total_out = scale_money(sum((m.expenses for m in monthly), Decimal("0.00")))
        net_cash = scale_money(total_in - total_out)
        positive_months = sum(1 for m in monthly if m.net_cash_movement > Decimal("0.00"))
        divisor = Decimal(max(1, len(monthly)))

        return CashFlowAnalyticsResponse(
            period_start=start,
            period_end=end,
            currency=business.currency,
            is_synthetic_demo=business.is_demo,
            total_inflows=total_in,
            total_outflows=total_out,
            net_cash_movement=net_cash,
            positive_cash_months=positive_months,
            total_months=len(monthly),
            average_monthly_inflow=scale_money(total_in / divisor),
            average_monthly_outflow=scale_money(total_out / divisor),
            monthly_cash_flow=monthly,
            top_inflow_counterparties=top_counterparties(txs, "IN", 5),
            top_outflow_counterparties=top_counterparties(txs, "OUT", 5),
            methodology_note="Cash inflows and outflows are aggregated from persisted transaction ledger entries.",
        )

    def get_working_capital(
        self,
        business: Business,
        as_of_date: date | None = None,
    ) -> WorkingCapitalResponse:
        report_date = as_of_date or DEFAULT_AS_OF
        all_invoices = self.repo.list_invoices(business.id)
        pending = sorted(
            [inv for inv in all_invoices if inv.unpaid_balance > Decimal("0.00")],
            key=lambda i: (-invoice_days_overdue(i, report_date), i.invoice_date),
        )
        receivables = scale_money(sum((i.unpaid_balance for i in pending), Decimal("0.00")))
        overdue_list = [i for i in pending if is_invoice_overdue(i, report_date)]
        overdue_total = scale_money(sum((i.unpaid_balance for i in overdue_list), Decimal("0.00")))

        stock_items: list[InventorySnapshot] = self.repo.list_latest_inventory(business.id)
        inventory_available = len(stock_items) > 0
        inventory_value = (
            scale_money(sum((s.total_value for s in stock_items), Decimal("0.00")))
            if inventory_available
            else Decimal("0.00")
        )

        payables_value = Decimal("0.00")
        payables_available = False
        wc_proxy = scale_money(receivables + inventory_value - payables_value)

        window_start = date.fromordinal(report_date.toordinal() - 180)
        credit_sales = scale_money(
            sum(
                (Decimal(i.amount) for i in all_invoices if i.invoice_date >= window_start),
                Decimal("0.00"),
            )
        )
        dso_days = compute_dso(receivables, credit_sales, 180)

        buckets = [
            ["Current", 0, Decimal("0.00")],
            ["1–30 Days Overdue", 0, Decimal("0.00")],
            ["31–60 Days Overdue", 0, Decimal("0.00")],
            ["60+ Days Overdue", 0, Decimal("0.00")],
        ]
        for inv in pending:
            days = invoice_days_overdue(inv, report_date)
            idx = 0 if days <= 0 else (1 if days <= 30 else (2 if days <= 60 else 3))
            buckets[idx][1] += 1
            buckets[idx][2] += inv.unpaid_balance

        aging_dtos = [
            AgingBucketDto(bucket=b[0], count=b[1], amount=scale_money(b[2]))
            for b in buckets
        ]
        pending_dtos = [
            PendingInvoiceDto(
                invoice_number=i.invoice_number,
                customer_name=i.customer_name,
                invoice_date=i.invoice_date,
                due_date=i.due_date,
                amount=scale_money(i.amount),
                paid_amount=scale_money(i.paid_amount),
                balance_due=scale_money(i.unpaid_balance),
                status="OVERDUE" if is_invoice_overdue(i, report_date) else i.status,
                days_overdue=invoice_days_overdue(i, report_date),
            )
            for i in pending
        ]
        stock_dtos = [
            WorkingCapitalInventoryDto(
                sku=s.sku,
                product_name=s.product_name,
                quantity=s.quantity,
                unit_cost=scale_money(s.unit_cost),
                total_value=scale_money(s.total_value),
                snapshot_date=s.snapshot_date,
            )
            for s in stock_items
        ]

        limitations = [
            "Operating working-capital proxy = Receivables + Inventory − Payables (not a full balance sheet).",
            "Supplier payables were not supplied separately and default to ₹0.00 in the proxy.",
            "DSCR is marked NOT_AVAILABLE because no verified debt-service repayment schedule was uploaded.",
        ]

        return WorkingCapitalResponse(
            as_of_date=report_date,
            currency=business.currency,
            is_synthetic_demo=business.is_demo,
            receivables_outstanding=receivables,
            pending_invoice_count=len(pending),
            overdue_receivables=overdue_total,
            overdue_invoice_count=len(overdue_list),
            inventory_value=inventory_value,
            inventory_available=inventory_available,
            payables_value=payables_value,
            payables_available=payables_available,
            operating_working_capital_proxy=wc_proxy,
            dso_days=dso_days,
            dscr=None,
            aging_buckets=aging_dtos,
            pending_invoices=pending_dtos,
            inventory_items=stock_dtos,
            limitations=limitations,
        )
