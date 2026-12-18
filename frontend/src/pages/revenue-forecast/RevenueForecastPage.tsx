import { useState } from 'react';
import { AlertCircle, ArrowLeft } from 'lucide-react';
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
import { useRevenueForecastQuery } from '@/hooks/useMsmeQueries';
import { formatCompactInr, formatInr } from '@/utils/formatters';

export function RevenueForecastPage() {
  const { selectedBusiness, fallbackProfile, apiConnected } = useDemoWorkspace();
  const [horizonMonths, setHorizonMonths] = useState<3 | 6>(3);
  const { data, isLoading } = useRevenueForecastQuery(horizonMonths);

  const fallbackHistory = fallbackProfile.monthlySeries['12m'].map((p) => ({
    monthKey: p.month,
    monthLabel: `${p.month} 2026`,
    revenue: p.revenue,
  }));
  const hLen = fallbackHistory.length;
  const fallbackNext =
    hLen >= 3
      ? Math.round(
          fallbackHistory[hLen - 1].revenue * 0.5 +
            fallbackHistory[hLen - 2].revenue * 0.3 +
            fallbackHistory[hLen - 3].revenue * 0.2
        )
      : 0;

  const historicalSeries = data?.historicalSeries ?? fallbackHistory;
  const forecastSeries =
    data?.forecastSeries ??
    Array.from({ length: horizonMonths }, (_, idx) => ({
      monthKey: `2027-0${idx + 1}`,
      monthLabel: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'][idx] + ' 2027',
      predictedRevenue: fallbackNext,
      isForecast: true,
    }));

  const sufficientHistory = data ? data.sufficientHistory : historicalSeries.length >= 3;
  const method = data?.method ?? 'WEIGHTED_MOVING_AVERAGE_3M';
  const inputPeriod =
    data?.inputPeriod ??
    `${historicalSeries[0]?.monthLabel ?? ''} – ${
      historicalSeries[historicalSeries.length - 1]?.monthLabel ?? ''
    }`;

  // Combine for chart while keeping actual vs forecast fields strictly separate
  const combinedChart = [
    ...historicalSeries.slice(-6).map((h) => ({
      label: h.monthLabel,
      actualRevenue: Number(h.revenue),
      forecastRevenue: null as number | null,
    })),
    ...forecastSeries.map((f) => ({
      label: f.monthLabel,
      actualRevenue: null as number | null,
      forecastRevenue: Number(f.predictedRevenue),
    })),
  ];

  const nextMonthValue = forecastSeries[0]
    ? Number(forecastSeries[0].predictedRevenue)
    : 0;
  const projectedSum = forecastSeries.reduce(
    (s, f) => s + Number(f.predictedRevenue),
    0
  );

  return (
    <AppLayout sectionLabel="Business Intelligence" pageLabel="Revenue Forecast">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900">
              Revenue Forecast
            </h1>
            <span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-xs font-semibold text-sky-800">
              {method}
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Explainable baseline projection for {selectedBusiness.name} (
            {apiConnected ? 'Live Backend' : 'Demo Fallback'}).
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1">
            {([3, 6] as const).map((h) => (
              <button
                key={h}
                type="button"
                onClick={() => setHorizonMonths(h)}
                className={[
                  'rounded-md px-3 py-1.5 text-xs font-medium transition',
                  horizonMonths === h
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900',
                ].join(' ')}
              >
                Next {h} Months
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
          Calculating baseline revenue forecast...
        </div>
      )}

      {/* Forecast Summary KPIs */}
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Historical Observations
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {historicalSeries.length} Months
          </div>
          <div className="mt-1 text-xs text-slate-500">{inputPeriod}</div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Next Month Forecast
          </div>
          <div className="mt-2 text-2xl font-bold text-sky-700">
            {sufficientHistory ? formatInr(nextMonthValue) : 'Unavailable'}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            {forecastSeries[0]?.monthLabel ?? 'Requires ≥ 3 months history'}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            {horizonMonths}-Month Projected Total
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">
            {sufficientHistory ? formatInr(projectedSum) : 'Unavailable'}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Indicative baseline estimate
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="text-xs font-medium text-slate-500">
            Baseline Weights
          </div>
          <div className="mt-2 text-lg font-bold text-slate-900">
            0.5 / 0.3 / 0.2
          </div>
          <div className="mt-1 text-xs text-slate-500">
            Latest / Previous / Month Before
          </div>
        </div>
      </div>

      {/* Historical vs Forecast Chart + Formula Card */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Historical Actuals vs Baseline Forecast
              </h2>
              <p className="text-xs text-slate-500">
                Observed inflows and projected baseline are displayed separately
              </p>
            </div>
            <div className="flex items-center gap-4 text-xs font-medium text-slate-600">
              <span className="inline-flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-blue-700" />
                Historical Observed
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-sky-500" />
                Forecast (Baseline)
              </span>
            </div>
          </div>

          {!sufficientHistory ? (
            <div className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-800">
              Insufficient history: at least 3 monthly inflow records are
              required before generating a baseline forecast.
            </div>
          ) : (
            <div className="mt-4 h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={combinedChart}>
                  <CartesianGrid
                    strokeDasharray="3 3"
                    vertical={false}
                    stroke="#e2e8f0"
                  />
                  <XAxis
                    dataKey="label"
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
                    dataKey="actualRevenue"
                    name="Historical Observed"
                    fill="#1d4ed8"
                    radius={[4, 4, 0, 0]}
                  />
                  <Bar
                    dataKey="forecastRevenue"
                    name="Forecast (Baseline)"
                    fill="#0ea5e9"
                    radius={[4, 4, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section className="space-y-4 lg:col-span-4">
          {data?.formulaBasis && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="text-sm font-semibold text-slate-900">
                Formula Inputs
              </h2>
              <p className="mt-1 text-xs text-slate-500">
                {data.formulaBasis.formula}
              </p>
              <ul className="mt-3 space-y-2 text-xs">
                <li className="flex justify-between">
                  <span className="text-slate-600">
                    {data.formulaBasis.latestMonthLabel} (×0.5)
                  </span>
                  <strong className="text-slate-900">
                    {formatInr(Number(data.formulaBasis.latestRevenue))}
                  </strong>
                </li>
                <li className="flex justify-between">
                  <span className="text-slate-600">
                    {data.formulaBasis.previousMonthLabel} (×0.3)
                  </span>
                  <strong className="text-slate-900">
                    {formatInr(Number(data.formulaBasis.previousRevenue))}
                  </strong>
                </li>
                <li className="flex justify-between">
                  <span className="text-slate-600">
                    {data.formulaBasis.twoMonthsAgoLabel} (×0.2)
                  </span>
                  <strong className="text-slate-900">
                    {formatInr(Number(data.formulaBasis.twoMonthsAgoRevenue))}
                  </strong>
                </li>
              </ul>
            </div>
          )}

          <div className="rounded-xl border border-amber-200/80 bg-amber-50/50 p-5">
            <div className="flex items-center gap-2 text-xs font-semibold text-amber-900">
              <AlertCircle className="h-4 w-4 text-amber-700" />
              Forecast Limitations
            </div>
            <ul className="mt-2.5 list-disc space-y-1.5 pl-4 text-xs text-amber-900/90">
              {(data?.limitations ?? [
                'Baseline weighted moving average does not account for seasonality or one-off orders.',
                'Not validated against held-out out-of-time historical actuals.',
              ]).map((lim) => (
                <li key={lim}>{lim}</li>
              ))}
            </ul>
          </div>
        </section>
      </div>
    </AppLayout>
  );
}
