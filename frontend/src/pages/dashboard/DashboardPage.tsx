import { useEffect } from 'react';
import { Cpu, Download, Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import { CreditReadinessCard } from '@/components/dashboard/CreditReadinessCard';
import { KpiCard } from '@/components/dashboard/KpiCard';
import { RevenueExpensesCard } from '@/components/dashboard/RevenueExpensesCard';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { useDashboardQuery, useRevenueForecastQuery } from '@/hooks/useMsmeQueries';
import { KpiMetricItem } from '@/types/dashboard';
import { downloadTextFile, formatInr } from '@/utils/formatters';

export function DashboardPage() {
  const {
    selectedBusiness,
    fallbackProfile,
    horizon,
    setHorizon,
    dateRange,
    apiConnected,
    setWarningBadgeCount,
  } = useDemoWorkspace();

  const { data: liveData } = useDashboardQuery();
  const { data: mlForecast } = useRevenueForecastQuery(3);

  useEffect(() => {
    if (liveData) {
      setWarningBadgeCount(liveData.alerts.length);
    } else {
      setWarningBadgeCount(fallbackProfile.warnings.length);
    }
  }, [liveData, fallbackProfile.warnings.length, setWarningBadgeCount]);

  const fallbackKpis = fallbackProfile.kpis[horizon];
  const fallbackSeries = fallbackProfile.monthlySeries[horizon];

  const kpis: KpiMetricItem[] = liveData
    ? [
        {
          id: 'revenue',
          label: 'Total Revenue',
          value: Number(liveData.totalRevenue),
          subtext:
            liveData.revenueMomPercent != null
              ? `${Number(liveData.revenueMomPercent) >= 0 ? '+' : ''}${liveData.revenueMomPercent}% vs prev mo`
              : 'Persisted inflows',
          subtextType: 'up-positive',
          tone: 'blue',
          sparkline: liveData.monthlySeries.map((m) => Number(m.revenue)),
        },
        {
          id: 'expenses',
          label: 'Total Expenses',
          value: Number(liveData.totalExpenses),
          subtext:
            liveData.expenseMomPercent != null
              ? `${Number(liveData.expenseMomPercent) >= 0 ? '+' : ''}${liveData.expenseMomPercent}% vs prev mo`
              : 'Persisted outflows',
          subtextType: 'up-warning',
          tone: 'amber',
          sparkline: liveData.monthlySeries.map((m) => Number(m.expenses)),
        },
        {
          id: 'cashflow',
          label: 'Net Cash Flow',
          value: Number(liveData.netCashMovement),
          subtext:
            Number(liveData.netCashMovement) >= 0
              ? 'Positive cash movement'
              : 'Negative cash movement',
          subtextType: 'text',
          tone: 'green',
          sparkline: liveData.monthlySeries.map((m) => Number(m.netCashMovement)),
        },
        {
          id: 'receivables',
          label: 'Outstanding Receivables',
          value: Number(liveData.outstandingReceivables),
          subtext: `${liveData.pendingInvoiceCount} invoices pending`,
          subtextType: 'text',
          tone: 'red',
          sparkline: fallbackKpis[3]?.sparkline ?? [290, 320, 360, 425],
        },
        {
          id: 'working-capital',
          label: 'Working Capital',
          value: Number(liveData.workingCapitalProxy),
          subtext: 'Healthy liquidity indicator',
          subtextType: 'text',
          tone: 'green',
          sparkline: fallbackKpis[4]?.sparkline ?? [980, 1080, 1180, 1240],
        },
      ]
    : fallbackKpis;

  const monthlySeries = liveData
    ? liveData.monthlySeries.map((m) => ({
        month: m.monthLabel,
        revenue: Number(m.revenue),
        expenses: Number(m.expenses),
        netCashMovement: Number(m.netCashMovement),
      }))
    : fallbackSeries;

  const readiness = liveData
    ? {
        score: liveData.readiness.score ?? 0,
        maxScore: 100,
        statusLabel: liveData.readiness.statusLabel,
        headline: liveData.readiness.headline,
        summary: liveData.readiness.summary,
        disclaimer:
          liveData.readiness.limitations[
            liveData.readiness.limitations.length - 1
          ] ?? fallbackProfile.readiness.disclaimer,
        dataCompleteness: liveData.readiness.dataCompleteness,
        factors: liveData.readiness.factors.map((f) => ({
          name: f.name,
          label: f.label,
          weight: f.weight,
          score: f.score,
          status: f.status,
          explanation: f.explanation,
        })),
      }
    : fallbackProfile.readiness;

  const handleDownloadReport = () => {
    const summaryPayload = {
      businessName: selectedBusiness.name,
      period: dateRange.label,
      dataSource: apiConnected ? 'FASTAPI_BACKEND' : 'DEMO_FALLBACK',
      isSyntheticDemo: selectedBusiness.isDemo,
      disclaimer: readiness.disclaimer,
      kpis: kpis.map((k) => ({ label: k.label, value: k.value, note: k.subtext })),
      readiness: {
        score: readiness.score,
        maxScore: readiness.maxScore,
        dataCompleteness: readiness.dataCompleteness,
      },
    };
    downloadTextFile(
      `${selectedBusiness.name.toLowerCase().replace(/\s+/g, '-')}-financial-health.json`,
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
              Last updated: {fallbackProfile.lastUpdated}
            </span>
            <span className="rounded-full bg-slate-200/70 px-2 py-0.5 text-[11px] font-medium text-slate-600">
              {apiConnected ? 'FastAPI Connected · Demo Data' : 'Offline Demo Fallback'}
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
          <CreditReadinessCard readiness={readiness} />
        </div>
        <div className="lg:col-span-8">
          <RevenueExpensesCard
            horizon={horizon}
            onChangeHorizon={setHorizon}
            series={monthlySeries}
          />
        </div>
      </div>

      {/* ML Revenue Forecast & Expected Cash-Flow Trend Strip */}
      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-semibold text-slate-900">
                ML Revenue Forecast &amp; Expected Cash-Flow Trend
              </h2>
              <span className="inline-flex items-center gap-1 rounded-full bg-sky-100 px-2.5 py-0.5 text-[11px] font-semibold text-sky-800">
                <Cpu className="h-3 w-3" />
                {mlForecast?.modelName ?? 'XGBoost Regressor'}
              </span>
              <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[11px] font-medium text-amber-800">
                Predicted / Estimated
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-500">
              {mlForecast?.evaluation
                ? `${mlForecast.evaluation.validationPeriod}: ML RMSE ${formatInr(mlForecast.evaluation.modelRmse)} vs Baseline ${formatInr(mlForecast.evaluation.baselineRmse)} • Version ${mlForecast.modelVersion}`
                : 'Trained on UCI Online Retail monthly revenue with strictly causal lag, rolling, growth & calendar features.'}
            </p>
          </div>
          <Link
            to="/revenue-forecast"
            className="self-start rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-blue-600 hover:bg-slate-50"
          >
            Open Forecast Details →
          </Link>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
          {(mlForecast?.forecastSeries ?? []).map((pt) => (
            <div
              key={pt.monthKey}
              className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4"
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-700">
                  {pt.monthLabel}
                </span>
                <span className="rounded-full bg-sky-100 px-2 py-0.5 text-[10px] font-semibold text-sky-800">
                  ML Forecast
                </span>
              </div>
              <div className="mt-2 text-xl font-bold text-slate-900">
                {formatInr(Number(pt.predictedRevenue))}
              </div>
              <div className="mt-1 text-xs text-emerald-700">
                Expected net cash:{' '}
                <strong>
                  {formatInr(Number(pt.expectedNetCashMovement ?? 0), true)}
                </strong>
              </div>
            </div>
          ))}
        </div>
      </section>
    </AppLayout>
  );
}
