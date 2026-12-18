import { useState } from 'react';
import { ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';
import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import {
  useCashFlowAnalyticsQuery,
  useTransactionsQuery,
} from '@/hooks/useMsmeQueries';
import { formatCompactInr, formatInr } from '@/utils/formatters';

export function CashFlowPage() {
  const { selectedBusiness, fallbackProfile, horizon, dateRange, apiConnected } =
    useDemoWorkspace();
  const [directionFilter, setDirectionFilter] = useState<'ALL' | 'IN' | 'OUT'>(
    'ALL'
  );
  const [page, setPage] = useState(0);

  const { data: cfData } = useCashFlowAnalyticsQuery();
  const { data: txPage, isLoading: txLoading } = useTransactionsQuery(
    directionFilter === 'ALL' ? undefined : directionFilter,
    page,
    8
  );

  const fallbackSeries = fallbackProfile.monthlySeries[horizon];
  let running = 0;
  const chartData = cfData
    ? cfData.monthlyCashFlow.map((m) => ({
        month: m.monthLabel,
        inflows: Number(m.revenue),
        outflows: Number(m.expenses),
        cumulative: Number(m.cumulativeNetCash),
      }))
    : fallbackSeries.map((m) => {
        running += m.netCashMovement;
        return {
          month: m.month,
          inflows: m.revenue,
          outflows: m.expenses,
          cumulative: running,
        };
      });

  const totalInflows = cfData
    ? Number(cfData.totalInflows)
    : fallbackSeries.reduce((s, m) => s + m.revenue, 0);
  const totalOutflows = cfData
    ? Number(cfData.totalOutflows)
    : fallbackSeries.reduce((s, m) => s + m.expenses, 0);
  const netCash = cfData
    ? Number(cfData.netCashMovement)
    : totalInflows - totalOutflows;
  const positiveMonths = cfData
    ? cfData.positiveCashMonths
    : fallbackSeries.filter((m) => m.netCashMovement > 0).length;
  const totalMonths = cfData ? cfData.totalMonths : fallbackSeries.length;

  const topInflows = cfData?.topInflowCounterparties ?? [
    { counterparty: 'Vanguard Motors Ltd', totalAmount: Math.round(totalInflows * 0.55), transactionCount: 6 },
    { counterparty: 'Bharat Gears Pvt Ltd', totalAmount: Math.round(totalInflows * 0.30), transactionCount: 6 },
    { counterparty: 'EuroMech Components', totalAmount: Math.round(totalInflows * 0.15), transactionCount: 6 },
  ];

  const topOutflows = cfData?.topOutflowCounterparties ?? [
    { counterparty: 'Jindal Alloy Supply', totalAmount: Math.round(totalOutflows * 0.45), transactionCount: 6 },
    { counterparty: 'Apex Staff Payroll', totalAmount: Math.round(totalOutflows * 0.32), transactionCount: 6 },
    { counterparty: 'Western Freight Logistics', totalAmount: Math.round(totalOutflows * 0.12), transactionCount: 6 },
  ];

  return (
    <AppLayout
      sectionLabel="Business Intelligence"
      pageLabel="Cash Flow Analysis"
      showDateRange
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900">
              Cash Flow Analysis
            </h1>
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
              {apiConnected ? 'Live Ledger' : 'Demo Fallback'}
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Inflows, outflows, cumulative net cash movement, and transaction
            ledger for {selectedBusiness.name} ({dateRange.label}).
          </p>
        </div>

        <Link
          to="/dashboard"
          className="inline-flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
      </div>

      {/* 4 Cash Flow KPIs */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Cash Inflows (IN)
          </div>
          <div className="mt-2 text-2xl font-bold text-blue-700">
            {formatInr(totalInflows)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Sum of incoming transactions
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Cash Outflows (OUT)
          </div>
          <div className="mt-2 text-2xl font-bold text-amber-700">
            {formatInr(totalOutflows)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Sum of outgoing payments
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Net Cash Movement
          </div>
          <div
            className={`mt-2 text-2xl font-bold ${
              netCash >= 0 ? 'text-emerald-700' : 'text-rose-600'
            }`}
          >
            {formatInr(netCash)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Inflows minus outflows
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Positive Cash Months
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {positiveMonths} / {totalMonths}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Months with net cash &gt; ₹0
          </div>
        </div>
      </div>

      {/* Chart & Counterparty Breakdown */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-8">
          <h2 className="text-base font-semibold text-slate-900">
            Monthly Cash Movement &amp; Cumulative Trend
          </h2>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={chartData}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e2e8f0"
                />
                <XAxis
                  dataKey="month"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#64748b', fontSize: 12 }}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#64748b', fontSize: 12 }}
                  tickFormatter={(v: number) => formatCompactInr(v)}
                  width={56}
                />
                <Tooltip formatter={(v) => formatInr(Number(v ?? 0))} />
                <Bar
                  dataKey="inflows"
                  name="Cash Inflow"
                  fill="#1d4ed8"
                  radius={[4, 4, 0, 0]}
                  barSize={18}
                />
                <Bar
                  dataKey="outflows"
                  name="Cash Outflow"
                  fill="#d97706"
                  radius={[4, 4, 0, 0]}
                  barSize={18}
                />
                <Line
                  type="monotone"
                  dataKey="cumulative"
                  name="Cumulative Net Cash"
                  stroke="#15803d"
                  strokeWidth={2.5}
                  dot={{ r: 3 }}
                />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="space-y-4 lg:col-span-4">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-slate-900">
              Top Inflow Counterparties
            </h2>
            <ul className="mt-3 space-y-2.5 text-xs">
              {topInflows.map((c) => (
                <li
                  key={c.counterparty}
                  className="flex items-center justify-between border-b border-slate-100 pb-2 last:border-none"
                >
                  <span className="font-medium text-slate-700">
                    {c.counterparty}
                  </span>
                  <span className="font-semibold text-emerald-700">
                    {formatInr(Number(c.totalAmount))}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-slate-900">
              Top Outflow Counterparties
            </h2>
            <ul className="mt-3 space-y-2.5 text-xs">
              {topOutflows.map((c) => (
                <li
                  key={c.counterparty}
                  className="flex items-center justify-between border-b border-slate-100 pb-2 last:border-none"
                >
                  <span className="font-medium text-slate-700">
                    {c.counterparty}
                  </span>
                  <span className="font-semibold text-amber-700">
                    {formatInr(Number(c.totalAmount))}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </section>
      </div>

      {/* Persisted Transaction Ledger */}
      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Transaction Ledger
            </h2>
            <p className="text-xs text-slate-500">
              Normalized database transactions (updates immediately after CSV
              uploads)
            </p>
          </div>

          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1">
            {(['ALL', 'IN', 'OUT'] as const).map((dir) => (
              <button
                key={dir}
                type="button"
                onClick={() => {
                  setDirectionFilter(dir);
                  setPage(0);
                }}
                className={[
                  'rounded-md px-3 py-1 text-xs font-medium transition',
                  directionFilter === dir
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900',
                ].join(' ')}
              >
                {dir === 'ALL' ? 'All' : dir === 'IN' ? 'Inflows' : 'Outflows'}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2.5 pr-4">Date</th>
                <th className="py-2.5 pr-4">Description</th>
                <th className="py-2.5 pr-4">Category</th>
                <th className="py-2.5 pr-4">Counterparty</th>
                <th className="py-2.5 pr-4">Direction</th>
                <th className="py-2.5 text-right">Amount</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {txLoading && (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-xs text-slate-500">
                    Loading transactions...
                  </td>
                </tr>
              )}
              {!txLoading && txPage && txPage.items.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-xs text-slate-500">
                    No transactions found for the selected filter.
                  </td>
                </tr>
              )}
              {!txLoading &&
                txPage?.items.map((tx) => (
                  <tr key={tx.id} className="text-slate-700">
                    <td className="py-2.5 pr-4 whitespace-nowrap text-xs text-slate-500">
                      {tx.transactionDate}
                    </td>
                    <td className="py-2.5 pr-4 font-medium text-slate-900">
                      {tx.description}
                    </td>
                    <td className="py-2.5 pr-4 text-xs">
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-600">
                        {tx.category}
                      </span>
                    </td>
                    <td className="py-2.5 pr-4 text-xs text-slate-600">
                      {tx.counterparty ?? '—'}
                    </td>
                    <td className="py-2.5 pr-4">
                      <span
                        className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                          tx.direction === 'IN'
                            ? 'bg-emerald-100 text-emerald-700'
                            : 'bg-amber-100 text-amber-800'
                        }`}
                      >
                        {tx.direction}
                      </span>
                    </td>
                    <td
                      className={`py-2.5 text-right font-semibold ${
                        tx.direction === 'IN'
                          ? 'text-emerald-700'
                          : 'text-slate-900'
                      }`}
                    >
                      {formatInr(Number(tx.amount))}
                    </td>
                  </tr>
                ))}
              {!apiConnected && (
                <tr>
                  <td colSpan={6} className="py-4 text-center text-xs text-slate-500">
                    Start FastAPI backend to browse paginated ledger rows from
                    the database.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {txPage && txPage.totalPages > 1 && (
          <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs text-slate-500">
            <span>
              Page {txPage.page + 1} of {txPage.totalPages} ({txPage.totalElements}{' '}
              records)
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={page === 0}
                onClick={() => setPage((p) => Math.max(0, p - 1))}
                className="rounded-md border border-slate-200 px-3 py-1 font-medium text-slate-700 disabled:opacity-40"
              >
                Previous
              </button>
              <button
                type="button"
                disabled={page + 1 >= txPage.totalPages}
                onClick={() => setPage((p) => p + 1)}
                className="rounded-md border border-slate-200 px-3 py-1 font-medium text-slate-700 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </section>
    </AppLayout>
  );
}
