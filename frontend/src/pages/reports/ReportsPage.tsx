import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, Download } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { httpClient } from '@/services/api/httpClient';
import { downloadTextFile, formatInr } from '@/utils/formatters';

interface ReportPayload {
  businessName: string;
  industry: string;
  periodStart: string;
  periodEnd: string;
  disclaimer: string;
  summaryKpis: Record<string, number>;
  readiness: { score: number | null; band: string; dataCompleteness: number };
}

export function ReportsPage() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  const { data } = useQuery({
    queryKey: ['report', selectedBusiness.id, dateRange.from, dateRange.to],
    queryFn: async () => {
      const res = await httpClient.get<ReportPayload>(
        `/businesses/${selectedBusiness.id}/reports/financial-health`,
        { params: { from: dateRange.from, to: dateRange.to } }
      );
      return res.data;
    },
    enabled: apiConnected,
  });

  const handleExport = () => {
    downloadTextFile(
      `${selectedBusiness.name.toLowerCase().replace(/\s+/g, '-')}-report.json`,
      JSON.stringify(data ?? { business: selectedBusiness.name }, null, 2),
      'application/json'
    );
  };

  return (
    <AppLayout sectionLabel="Management" pageLabel="Financial Reports">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Financial Health Reports
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Consolidated summary for {selectedBusiness.name} ({dateRange.label}).
          </p>
        </div>
        <div className="flex gap-3">
          <button
            type="button"
            onClick={handleExport}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-blue-700"
          >
            <Download className="h-4 w-4" />
            Download JSON Report
          </button>
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
          >
            <ArrowLeft className="h-4 w-4" />
            Overview
          </Link>
        </div>
      </div>

      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <p className="rounded-lg bg-amber-50 px-3.5 py-2 text-xs text-amber-900">
          {data?.disclaimer ??
            'Indicative prototype financial-health summary. Not an official credit score or loan approval.'}
        </p>

        <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-lg border border-slate-100 bg-slate-50 p-4">
            <div className="text-xs text-slate-500">Total Revenue</div>
            <div className="mt-1 text-lg font-bold text-slate-900">
              {formatInr(Number(data?.summaryKpis?.totalRevenue ?? 2480000))}
            </div>
          </div>
          <div className="rounded-lg border border-slate-100 bg-slate-50 p-4">
            <div className="text-xs text-slate-500">Total Expenses</div>
            <div className="mt-1 text-lg font-bold text-slate-900">
              {formatInr(Number(data?.summaryKpis?.totalExpenses ?? 1620000))}
            </div>
          </div>
          <div className="rounded-lg border border-slate-100 bg-slate-50 p-4">
            <div className="text-xs text-slate-500">Net Cash Movement</div>
            <div className="mt-1 text-lg font-bold text-emerald-700">
              {formatInr(Number(data?.summaryKpis?.netCashMovement ?? 860000))}
            </div>
          </div>
          <div className="rounded-lg border border-slate-100 bg-slate-50 p-4">
            <div className="text-xs text-slate-500">Indicative Index</div>
            <div className="mt-1 text-lg font-bold text-blue-700">
              {data?.readiness?.score ?? 76} / 100 ({data?.readiness?.dataCompleteness ?? 88}% data)
            </div>
          </div>
        </div>
      </section>
    </AppLayout>
  );
}
