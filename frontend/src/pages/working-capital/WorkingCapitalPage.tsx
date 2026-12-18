import { ArrowLeft, Info } from 'lucide-react';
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
import { useWorkingCapitalQuery } from '@/hooks/useMsmeQueries';
import { formatCompactInr, formatInr } from '@/utils/formatters';

export function WorkingCapitalPage() {
  const { selectedBusiness, apiConnected } = useDemoWorkspace();
  const { data, isLoading } = useWorkingCapitalQuery();

  const receivables = data ? Number(data.receivablesOutstanding) : 425000;
  const overdue = data ? Number(data.overdueReceivables) : 155000;
  const inventoryVal = data ? Number(data.inventoryValue) : 815000;
  const payablesVal = data ? Number(data.payablesValue) : 0;
  const wcProxy = data
    ? Number(data.operatingWorkingCapitalProxy)
    : receivables + inventoryVal - payablesVal;
  const dsoDays = data?.dsoDays != null ? Number(data.dsoDays) : 42.5;

  const agingBuckets = data?.agingBuckets ?? [
    { bucket: 'Current', count: 8, amount: 270000 },
    { bucket: '1–30 Days Overdue', count: 2, amount: 70000 },
    { bucket: '31–60 Days Overdue', count: 1, amount: 40000 },
    { bucket: '60+ Days Overdue', count: 1, amount: 45000 },
  ];

  return (
    <AppLayout sectionLabel="Business Intelligence" pageLabel="Working Capital">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900">
              Working Capital &amp; Receivables
            </h1>
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
              {apiConnected ? 'Live API Data' : 'Demo Fallback'}
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Operating working-capital proxy, invoice aging, DSO, and inventory
            valuation for {selectedBusiness.name}.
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

      {isLoading && (
        <div className="mt-4 rounded-xl border border-slate-200 bg-white px-4 py-3 text-xs text-slate-500">
          Loading working capital metrics...
        </div>
      )}

      {/* 5 Aligned KPIs */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Working Capital Proxy
          </div>
          <div className="mt-2 text-2xl font-bold text-emerald-700">
            {formatInr(wcProxy)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Receivables + Inventory − Payables
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Outstanding Receivables
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {formatInr(receivables)}
          </div>
          <div className="mt-1 text-xs text-rose-600">
            {data?.pendingInvoiceCount ?? 12} invoices pending
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Overdue Receivables
          </div>
          <div className="mt-2 text-2xl font-bold text-rose-600">
            {formatInr(overdue)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            {data?.overdueInvoiceCount ?? 4} overdue invoices
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Inventory Valuation
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {formatInr(inventoryVal)}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Latest stock snapshot
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Estimated DSO / DSCR
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {dsoDays != null ? `${dsoDays} days` : 'N/A'}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            DSCR: NOT_AVAILABLE
          </div>
        </div>
      </div>

      {/* Aging Chart + Formula & Caveats */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-7">
          <h2 className="text-base font-semibold text-slate-900">
            Receivables Aging Buckets
          </h2>
          <p className="text-xs text-slate-500">
            Unpaid invoice balances grouped by days past due date
          </p>
          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={agingBuckets.map((b) => ({
                  bucket: b.bucket,
                  amount: Number(b.amount),
                }))}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e2e8f0"
                />
                <XAxis
                  dataKey="bucket"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#64748b', fontSize: 11 }}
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
                  dataKey="amount"
                  name="Balance Due"
                  fill="#1d4ed8"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-5">
          <h2 className="text-base font-semibold text-slate-900">
            Proxy Composition &amp; Caveats
          </h2>
          <div className="mt-4 space-y-2.5 rounded-xl bg-slate-50 p-4 text-xs">
            <div className="flex justify-between">
              <span className="text-slate-600">+ Unpaid Receivables</span>
              <strong className="text-slate-900">{formatInr(receivables)}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">+ Inventory Value</span>
              <strong className="text-slate-900">{formatInr(inventoryVal)}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">− Supplier Payables</span>
              <strong className="text-slate-500">
                {data?.payablesAvailable ? formatInr(payablesVal) : '₹0 (Not supplied)'}
              </strong>
            </div>
            <div className="flex justify-between border-t border-slate-200 pt-2 text-sm">
              <span className="font-semibold text-slate-800">
                Operating Working-Capital Proxy
              </span>
              <strong className="text-emerald-700">{formatInr(wcProxy)}</strong>
            </div>
          </div>

          <div className="mt-4 space-y-1.5 text-xs text-slate-500">
            <div className="flex items-center gap-1.5 font-semibold text-slate-700">
              <Info className="h-3.5 w-3.5 text-blue-600" />
              Method Limitations
            </div>
            {(data?.limitations ?? [
              'Operating working-capital proxy is not a complete balance sheet.',
              'DSCR is marked NOT_AVAILABLE because debt-service data is absent.',
            ]).map((lim) => (
              <p key={lim}>• {lim}</p>
            ))}
          </div>
        </section>
      </div>

      {/* Pending Invoices & Inventory Tables */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-7">
          <h2 className="text-base font-semibold text-slate-900">
            Pending &amp; Overdue Invoices
          </h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 uppercase text-slate-500">
                  <th className="py-2 pr-3">Invoice #</th>
                  <th className="py-2 pr-3">Customer</th>
                  <th className="py-2 pr-3">Due Date</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2 text-right">Balance Due</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(data?.pendingInvoices ?? []).map((inv) => (
                  <tr key={inv.invoiceNumber} className="text-slate-700">
                    <td className="py-2.5 pr-3 font-semibold text-slate-900">
                      {inv.invoiceNumber}
                    </td>
                    <td className="py-2.5 pr-3">{inv.customerName}</td>
                    <td className="py-2.5 pr-3 text-slate-500">
                      {inv.dueDate ?? '—'}
                    </td>
                    <td className="py-2.5 pr-3">
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                          inv.status === 'OVERDUE'
                            ? 'bg-rose-100 text-rose-700'
                            : 'bg-amber-100 text-amber-800'
                        }`}
                      >
                        {inv.status}
                        {inv.daysOverdue > 0 ? ` (${inv.daysOverdue}d)` : ''}
                      </span>
                    </td>
                    <td className="py-2.5 text-right font-semibold text-slate-900">
                      {formatInr(Number(inv.balanceDue))}
                    </td>
                  </tr>
                ))}
                {(!data || data.pendingInvoices.length === 0) && (
                  <tr>
                    <td colSpan={5} className="py-4 text-center text-slate-500">
                      Connect backend to view all pending invoice line items.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-5">
          <h2 className="text-base font-semibold text-slate-900">
            Inventory Snapshot Valuation
          </h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 uppercase text-slate-500">
                  <th className="py-2 pr-3">SKU</th>
                  <th className="py-2 pr-3">Product</th>
                  <th className="py-2 pr-3">Qty</th>
                  <th className="py-2 text-right">Total Value</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(data?.inventoryItems ?? []).map((item) => (
                  <tr key={item.sku} className="text-slate-700">
                    <td className="py-2.5 pr-3 font-semibold text-slate-900">
                      {item.sku}
                    </td>
                    <td className="py-2.5 pr-3">{item.productName}</td>
                    <td className="py-2.5 pr-3">{item.quantity}</td>
                    <td className="py-2.5 text-right font-semibold text-slate-900">
                      {formatInr(Number(item.totalValue))}
                    </td>
                  </tr>
                ))}
                {(!data || data.inventoryItems.length === 0) && (
                  <tr>
                    <td colSpan={4} className="py-4 text-center text-slate-500">
                      Connect backend to view SKU stock valuation items.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </AppLayout>
  );
}
