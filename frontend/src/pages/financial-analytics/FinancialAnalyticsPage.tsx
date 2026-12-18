import { ArrowLeft, ArrowUpRight, Info } from 'lucide-react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { useRevenueAnalyticsQuery } from '@/hooks/useMsmeQueries';
import { ChartHorizon } from '@/types/dashboard';
import { formatCompactInr, formatInr } from '@/utils/formatters';

const HORIZON_OPTIONS: { id: ChartHorizon; label: string }[] = [
  { id: '6m', label: '6 Months' },
  { id: '12m', label: '12 Months' },
  { id: 'fy', label: 'This Financial Year' },
];

export function FinancialAnalyticsPage() {
  const {
    selectedBusiness,
    fallbackProfile,
    horizon,
    setHorizon,
    dateRange,
    apiConnected,
  } = useDemoWorkspace();
  const { data, isLoading } = useRevenueAnalyticsQuery();

  const fallbackSeries = fallbackProfile.monthlySeries[horizon];
  const fallbackRev = fallbackSeries.reduce((sum, p) => sum + p.revenue, 0);
  const fallbackExp = fallbackSeries.reduce((sum, p) => sum + p.expenses, 0);

  const totalRevenue = data ? Number(data.totalRevenue) : fallbackRev;
  const totalExpenses = data ? Number(data.totalExpenses) : fallbackExp;
  const netCash = data
    ? Number(data.netCashMovement)
    : totalRevenue - totalExpenses;
  const expenseRatio =
    data?.expenseToRevenuePercent != null
      ? Number(data.expenseToRevenuePercent)
      : totalRevenue > 0
        ? Math.round((totalExpenses / totalRevenue) * 1000) / 10
        : 0;

  const series = data
    ? data.monthlySeries.map((m) => ({
        month: m.monthLabel,
        revenue: Number(m.revenue),
        expenses: Number(m.expenses),
        netCash: Number(m.netCashMovement),
      }))
    : fallbackSeries.map((m) => ({
        month: m.month,
        revenue: m.revenue,
        expenses: m.expenses,
        netCash: m.netCashMovement,
      }));

  const revenueCategories = data?.revenueByCategory ?? [
    { category: 'OEM_CONTRACT', amount: Math.round(totalRevenue * 0.55), sharePercent: 55.0 },
    { category: 'CUSTOMER_RECEIPT', amount: Math.round(totalRevenue * 0.30), sharePercent: 30.0 },
    { category: 'EXPORT_ORDER', amount: Math.round(totalRevenue * 0.15), sharePercent: 15.0 },
  ];

  const expenseCategories = data?.expenseByCategory ?? [
    { category: 'RAW_MATERIAL', amount: Math.round(totalExpenses * 0.45), sharePercent: 45.0 },
    { category: 'PAYROLL', amount: Math.round(totalExpenses * 0.32), sharePercent: 32.0 },
    { category: 'LOGISTICS', amount: Math.round(totalExpenses * 0.12), sharePercent: 12.0 },
    { category: 'UTILITIES', amount: Math.round(totalExpenses * 0.11), sharePercent: 11.0 },
  ];

  return (
    <AppLayout
      sectionLabel="Business Intelligence"
      pageLabel="Financial Analytics"
      showDateRange
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900">
              Financial Analytics
            </h1>
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
              {apiConnected ? 'Live API Data' : 'Demo Fallback'}
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Revenue, operating expenses, and category distribution for{' '}
            {selectedBusiness.name} ({dateRange.label}).
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1">
            {HORIZON_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setHorizon(opt.id)}
                className={[
                  'rounded-md px-3 py-1.5 text-xs font-medium transition',
                  horizon === opt.id
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900',
                ].join(' ')}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
          >
            <ArrowLeft className="h-4 w-4" />
            Overview
          </Link>
        </div>
      </div>

      {isLoading && (
        <div className="mt-4 rounded-xl border border-slate-200 bg-white px-4 py-3 text-xs text-slate-500">
          Loading financial analytics from backend...
        </div>
      )}

      {/* 4 Summary Cards aligned with Overview */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">Total Revenue</div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {formatInr(totalRevenue)}
          </div>
          <div className="mt-1.5 inline-flex items-center gap-1 text-xs font-medium text-emerald-700">
            <ArrowUpRight className="h-3.5 w-3.5" />
            {data?.revenueMomPercent != null
              ? `${Number(data.revenueMomPercent) >= 0 ? '+' : ''}${data.revenueMomPercent}% vs prev mo`
              : 'Synced with Overview'}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">Total Expenses</div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {formatInr(totalExpenses)}
          </div>
          <div className="mt-1.5 text-xs font-medium text-amber-700">
            {data?.expenseMomPercent != null
              ? `${Number(data.expenseMomPercent) >= 0 ? '+' : ''}${data.expenseMomPercent}% vs prev mo`
              : 'Operating cash outflows'}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Net Cash Movement
          </div>
          <div className="mt-2 text-2xl font-bold text-emerald-700">
            {formatInr(netCash)}
          </div>
          <div className="mt-1.5 text-xs text-slate-500">
            Inflows minus outflows (not profit)
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Expense-to-Revenue Ratio
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {expenseRatio}%
          </div>
          <div className="mt-1.5 text-xs text-slate-500">
            Lower ratio indicates stronger cash margin
          </div>
        </div>
      </div>

      {/* Main Chart + Category Breakdowns */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-7">
          <h2 className="text-base font-semibold text-slate-900">
            Monthly Revenue vs Operating Expenses
          </h2>
          <p className="text-xs text-slate-500">
            Exact monthly totals aggregated from persisted ledger records
          </p>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={series}>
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
                  dataKey="revenue"
                  name="Revenue"
                  fill="#1d4ed8"
                  radius={[4, 4, 0, 0]}
                />
                <Bar
                  dataKey="expenses"
                  name="Expenses"
                  fill="#b45309"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="space-y-6 lg:col-span-5">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-base font-semibold text-slate-900">
              Revenue Sources
            </h2>
            <div className="mt-4 space-y-3">
              {revenueCategories.map((cat) => (
                <div key={cat.category}>
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-slate-700">
                      {cat.category.replace(/_/g, ' ')}
                    </span>
                    <span className="font-semibold text-slate-900">
                      {formatInr(Number(cat.amount))} ({cat.sharePercent}%)
                    </span>
                  </div>
                  <div className="mt-1.5 h-2 rounded-full bg-slate-100">
                    <div
                      className="h-2 rounded-full bg-blue-600"
                      style={{ width: `${Math.min(100, Number(cat.sharePercent))}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-base font-semibold text-slate-900">
              Expense Breakdown
            </h2>
            <div className="mt-4 space-y-3">
              {expenseCategories.map((cat) => (
                <div key={cat.category}>
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-slate-700">
                      {cat.category.replace(/_/g, ' ')}
                    </span>
                    <span className="font-semibold text-slate-900">
                      {formatInr(Number(cat.amount))} ({cat.sharePercent}%)
                    </span>
                  </div>
                  <div className="mt-1.5 h-2 rounded-full bg-slate-100">
                    <div
                      className="h-2 rounded-full bg-amber-600"
                      style={{ width: `${Math.min(100, Number(cat.sharePercent))}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>

      {/* Monthly Table + Docs Caveat */}
      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-slate-900">
            Monthly Performance Table
          </h2>
          <span className="inline-flex items-center gap-1.5 text-xs text-slate-500">
            <Info className="h-3.5 w-3.5 text-blue-600" />
            {data?.methodologyNote ??
              'Net cash movement reflects inflows minus outflows and is not accounting profit.'}
          </span>
        </div>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2.5 pr-4">Month</th>
                <th className="py-2.5 pr-4">Inflows</th>
                <th className="py-2.5 pr-4">Outflows</th>
                <th className="py-2.5 pr-4">Net Cash Movement</th>
                <th className="py-2.5">Expense Ratio</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {series.map((row) => {
                const ratio =
                  row.revenue > 0
                    ? ((row.expenses / row.revenue) * 100).toFixed(1)
                    : '—';
                return (
                  <tr key={row.month} className="text-slate-700">
                    <td className="py-2.5 pr-4 font-medium text-slate-900">
                      {row.month}
                    </td>
                    <td className="py-2.5 pr-4">{formatInr(row.revenue)}</td>
                    <td className="py-2.5 pr-4">{formatInr(row.expenses)}</td>
                    <td
                      className={`py-2.5 pr-4 font-semibold ${
                        row.netCash >= 0 ? 'text-emerald-700' : 'text-rose-600'
                      }`}
                    >
                      {formatInr(row.netCash)}
                    </td>
                    <td className="py-2.5">{ratio}%</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </AppLayout>
  );
}
