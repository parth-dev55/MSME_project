import { Download, Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import { CreditReadinessCard } from '@/components/dashboard/CreditReadinessCard';
import { KpiCard } from '@/components/dashboard/KpiCard';
import { RevenueExpensesCard } from '@/components/dashboard/RevenueExpensesCard';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { downloadTextFile } from '@/utils/formatters';

export function DashboardPage() {
  const { selectedBusiness, horizon, setHorizon, dateRangeLabel } =
    useDemoWorkspace();

  const kpis = selectedBusiness.kpis[horizon];
  const monthlySeries = selectedBusiness.monthlySeries[horizon];

  const handleDownloadReport = () => {
    const summaryPayload = {
      businessName: selectedBusiness.name,
      period: dateRangeLabel,
      lastUpdated: selectedBusiness.lastUpdated,
      isSyntheticDemo: selectedBusiness.isSyntheticDemo,
      disclaimer: selectedBusiness.readiness.disclaimer,
      kpis: kpis.map((k) => ({ label: k.label, value: k.value, note: k.subtext })),
      readiness: {
        score: selectedBusiness.readiness.score,
        maxScore: selectedBusiness.readiness.maxScore,
        dataCompleteness: selectedBusiness.readiness.dataCompleteness,
      },
    };
    downloadTextFile(
      `${selectedBusiness.id}-financial-health.json`,
      JSON.stringify(summaryPayload, null, 2),
      'application/json'
    );
  };

  return (
    <AppLayout sectionLabel="Dashboard" pageLabel="Overview" showDateRange>
      {/* Greeting & Primary Actions */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Good Morning, {selectedBusiness.ownerFirstName}
          </h1>
          <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-slate-500">
            <span>Here is your business financial health overview.</span>
            <span className="text-xs text-slate-400">
              Last updated: {selectedBusiness.lastUpdated}
            </span>
            <span className="rounded-full bg-slate-200/70 px-2 py-0.5 text-[11px] font-medium text-slate-600">
              Demo Mode
            </span>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Link
            to="/data-upload"
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white shadow-sm transition hover:bg-blue-700"
          >
            <Upload className="h-4 w-4" />
            Upload Financial Data
          </Link>
          <button
            type="button"
            onClick={handleDownloadReport}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50"
          >
            <Download className="h-4 w-4" />
            Download Report
          </button>
        </div>
      </div>

      {/* 5 KPI Summary Cards */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {kpis.map((item) => (
          <KpiCard key={item.id} item={item} />
        ))}
      </div>

      {/* Credit Readiness & Revenue vs Expenses */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4">
          <CreditReadinessCard readiness={selectedBusiness.readiness} />
        </div>
        <div className="lg:col-span-8">
          <RevenueExpensesCard
            horizon={horizon}
            onChangeHorizon={setHorizon}
            series={monthlySeries}
          />
        </div>
      </div>
    </AppLayout>
  );
}
