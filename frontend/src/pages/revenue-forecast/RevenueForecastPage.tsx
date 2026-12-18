import { useState } from 'react';
import {
  AlertTriangle,
  Award,
  BarChart3,
  CalendarClock,
  Cpu,
  Database,
  RefreshCw,
  ShieldAlert,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import {
  useRetrainRevenueForecastMutation,
  useRevenueForecastQuery,
} from '@/hooks/useMsmeQueries';
import { formatCompactInr, formatInr } from '@/utils/formatters';

function formatGbpMetric(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value)) return 'N/A';
  return `£${Math.round(value).toLocaleString('en-US')}`;
}

export function RevenueForecastPage() {
  const [horizonMonths, setHorizonMonths] = useState<number>(3);
  const { selectedBusiness } = useDemoWorkspace();
  const {
    data,
    isLoading,
    isError,
    error,
  } = useRevenueForecastQuery(horizonMonths);
  const retrainMutation = useRetrainRevenueForecastMutation();

  const historical = data?.historicalSeries ?? [];
  const forecasts = data?.forecastSeries ?? [];
  const evaluation = data?.evaluation ?? null;
  const datasetSummary = data?.datasetSummary ?? null;
  const modelComparison = data?.modelComparison ?? [];

  // Build unified chronological chart data keeping Actuals and Predictions strictly distinct
  const chartData = [
    ...historical.map((h) => ({
      monthLabel: h.monthLabel,
      actualRevenue: Number(h.revenue),
      backtestPredictedRevenue:
        h.predictedBacktestRevenue != null
          ? Number(h.predictedBacktestRevenue)
          : null,
      predictedFutureRevenue: null as number | null,
      baselineRevenue: null as number | null,
      seriesType: 'Historical Actual',
    })),
    ...forecasts.map((f) => ({
      monthLabel: f.monthLabel,
      actualRevenue: null as number | null,
      backtestPredictedRevenue: null as number | null,
      predictedFutureRevenue: Number(f.predictedRevenue),
      baselineRevenue:
        f.baselineRevenue != null ? Number(f.baselineRevenue) : null,
      seriesType: 'ML Forecast',
    })),
  ];

  const cashFlowTrendData = forecasts.map((f) => ({
    monthLabel: f.monthLabel,
    predictedRevenue: Number(f.predictedRevenue),
    expectedExpenses: Number(f.expectedExpensesEstimate ?? 0),
    expectedNetCash: Number(f.expectedNetCashMovement ?? 0),
  }));

  const featureWeightEntries = Object.entries(evaluation?.featureWeights ?? {})
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));

  const statusTone =
    data?.dataSufficiencyStatus === 'SUFFICIENT_FOR_ML'
      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
      : data?.dataSufficiencyStatus === 'BASELINE_FALLBACK_ONLY'
        ? 'bg-amber-50 text-amber-800 border-amber-200'
        : 'bg-rose-50 text-rose-700 border-rose-200';

  return (
    <div className="space-y-6 pb-8">
      {/* Header */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:flex-row lg:items-center lg:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold tracking-tight text-slate-900">
              ML Revenue &amp; Cash-Flow Forecast
            </h1>
            <span
              className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${statusTone}`}
            >
              <Cpu className="h-3.5 w-3.5" />
              {data?.dataSufficiencyStatus ?? 'LOADING'}
            </span>
            {data?.isSyntheticDemo && (
              <span className="rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
                Synthetic Business Ledger
              </span>
            )}
            <span className="rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-800">
              Prototype ML (Not Production Ready)
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-600">
            Forecasts for <strong>{selectedBusiness.name}</strong> powered by causal
            UCI Online Retail pre-trained pipeline (
            <strong>{data?.modelName ?? 'Loading...'}</strong>) with explicit baseline comparison.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="inline-flex rounded-xl border border-slate-200 bg-slate-50 p-1">
            {[3, 6, 12].map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setHorizonMonths(m)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  horizonMonths === m
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {m}M Horizon
              </button>
            ))}
          </div>

          <button
            type="button"
            disabled={retrainMutation.isPending}
            onClick={() => retrainMutation.mutate(horizonMonths)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-blue-700 disabled:opacity-60"
          >
            <RefreshCw
              className={`h-3.5 w-3.5 ${retrainMutation.isPending ? 'animate-spin' : ''}`}
            />
            {retrainMutation.isPending ? 'Retraining UCI Pipeline...' : 'Retrain UCI ML Model'}
          </button>
        </div>
      </div>

      {isLoading && (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          Loading historical transactions and executing saved ML forecasting pipeline...
        </div>
      )}

      {isError && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">
          Failed to load forecast:{' '}
          {error instanceof Error ? error.message : 'Unexpected backend error'}
        </div>
      )}

      {data && (
        <>
          {/* KPI Summary Strip */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                <span>Selected Forecast Engine</span>
                <Cpu className="h-4 w-4 text-blue-600" />
              </div>
              <div className="mt-2 text-lg font-bold text-slate-900">
                {data.modelName}
              </div>
              <div className="mt-1 text-xs text-slate-500">
                Version: <span className="font-mono">{data.modelVersion}</span>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                <span>Historical Window</span>
                <CalendarClock className="h-4 w-4 text-indigo-600" />
              </div>
              <div className="mt-2 text-lg font-bold text-slate-900">
                {data.historyMonths} Months
              </div>
              <div className="mt-1 text-xs text-slate-500">
                {data.inputPeriod}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                <span>Predicted Forecast Period</span>
                <TrendingUp className="h-4 w-4 text-emerald-600" />
              </div>
              <div className="mt-2 text-lg font-bold text-slate-900">
                {data.forecastPeriod ?? 'Insufficient History'}
              </div>
              <div className="mt-1 text-xs text-slate-500">
                Next Month Est:{' '}
                {forecasts[0]
                  ? formatInr(Number(forecasts[0].predictedRevenue))
                  : 'N/A'}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                <span>Business Backtest vs UCI Walk-Forward</span>
                <BarChart3 className="h-4 w-4 text-amber-600" />
              </div>
              <div className="mt-2 text-lg font-bold text-slate-900">
                {evaluation
                  ? `RMSE ${formatInr(evaluation.modelRmse)}`
                  : 'Baseline Mode'}
              </div>
              <div className="mt-1 text-xs text-slate-500">
                {evaluation
                  ? `MA Baseline: ${formatInr(evaluation.baselineRmse)} • UCI WF: ${formatGbpMetric(evaluation.uciWalkForwardRmse)}`
                  : 'Requires 6+ months for ML backtest'}
              </div>
            </div>
          </div>

          {/* Main Chart: Historical Actual vs Backtest Predicted vs Future Forecast */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-4 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  Actual vs. Predicted Historical Backtest &amp; Future Forecast
                </h2>
                <p className="text-xs text-slate-500">
                  Solid blue bars are recorded <strong>Actuals</strong> ({data.currency}). Violet
                  line plots 1-step-ahead causal <strong>Model Backtest</strong> on historical
                  months. Emerald bars show out-of-sample <strong>ML Forecasts</strong> vs.
                  amber Weighted MA baseline.
                </p>
              </div>
              <div className="flex flex-wrap gap-2 text-[11px] font-medium">
                <span className="rounded-md bg-blue-50 px-2 py-1 text-blue-700">
                  Recorded Actuals
                </span>
                <span className="rounded-md bg-violet-50 px-2 py-1 text-violet-700">
                  Causal Backtest
                </span>
                <span className="rounded-md bg-emerald-50 px-2 py-1 text-emerald-700">
                  Future ML Forecast
                </span>
              </div>
            </div>

            {chartData.length > 0 ? (
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis
                      dataKey="monthLabel"
                      tick={{ fontSize: 11, fill: '#475569' }}
                    />
                    <YAxis
                      tickFormatter={(v) => formatCompactInr(Number(v))}
                      tick={{ fontSize: 11, fill: '#475569' }}
                      width={78}
                    />
                    <Tooltip
                      formatter={(val, name) => [
                        val != null ? formatInr(Number(val)) : 'N/A',
                        String(name),
                      ]}
                    />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                    <Bar
                      dataKey="actualRevenue"
                      name="Historical Actual Revenue"
                      fill="#2563EB"
                      radius={[4, 4, 0, 0]}
                    />
                    <Bar
                      dataKey="predictedFutureRevenue"
                      name="Predicted Future Revenue (ML)"
                      fill="#10B981"
                      radius={[4, 4, 0, 0]}
                    />
                    <Line
                      type="monotone"
                      dataKey="backtestPredictedRevenue"
                      name="Causal Backtest Predicted"
                      stroke="#7C3AED"
                      strokeWidth={2.5}
                      dot={{ r: 3.5 }}
                      connectNulls={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="baselineRevenue"
                      name="Weighted MA Baseline (0.5/0.3/0.2)"
                      stroke="#F59E0B"
                      strokeWidth={2}
                      strokeDasharray="5 5"
                      dot={{ r: 3 }}
                      connectNulls={false}
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p className="py-8 text-center text-sm text-slate-500">
                No historical monthly series available to chart.
              </p>
            )}
          </div>

          {/* UCI Dataset & Chronological Model Comparison Table */}
          {datasetSummary && modelComparison.length > 0 && (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <Database className="h-4 w-4 text-blue-600" />
                    <h2 className="text-base font-semibold text-slate-900">
                      UCI Online Retail Model Comparison &amp; Validation Benchmark
                    </h2>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">
                    Dataset: <strong>{datasetSummary.datasetName}</strong> •{' '}
                    {datasetSummary.rawRows.toLocaleString()} raw rows &rarr;{' '}
                    {datasetSummary.cleanRows.toLocaleString()} clean transactions &rarr;{' '}
                    <strong>{datasetSummary.completeMonths} complete months</strong> (
                    {datasetSummary.completeMonthRange}). Excluded partial:{' '}
                    {datasetSummary.excludedPartialMonths.join(', ') || 'None'}.
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Chronological Splits (no random shuffle): Train{' '}
                    <code>{datasetSummary.trainMonths.join(', ')}</code> | Val{' '}
                    <code>{datasetSummary.validationMonths.join(', ')}</code> | Test{' '}
                    <code>{datasetSummary.testMonths.join(', ')}</code>. Selection:{' '}
                    {datasetSummary.selectionCriterion}
                  </p>
                </div>
                <span className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
                  Currency: {datasetSummary.currency}
                </span>
              </div>

              <div className="mt-4 overflow-x-auto">
                <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                  <thead className="bg-slate-50 text-slate-600">
                    <tr>
                      <th className="px-3 py-2.5 font-semibold">Candidate Model</th>
                      <th className="px-3 py-2.5 font-semibold">Val RMSE</th>
                      <th className="px-3 py-2.5 font-semibold">Test MAE</th>
                      <th className="px-3 py-2.5 font-semibold">Test RMSE</th>
                      <th className="px-3 py-2.5 font-semibold">Test MAPE</th>
                      <th className="px-3 py-2.5 font-semibold">Walk-Forward RMSE</th>
                      <th className="px-3 py-2.5 font-semibold">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {modelComparison.map((row) => (
                      <tr
                        key={row.modelKey}
                        className={row.isSelected ? 'bg-emerald-50/50' : ''}
                      >
                        <td className="px-3 py-2.5 font-medium text-slate-900">
                          <div className="flex items-center gap-2">
                            <span>{row.modelName}</span>
                            {row.isBaseline && (
                              <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold text-slate-600">
                                Baseline
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="px-3 py-2.5 font-mono text-slate-700">
                          {formatGbpMetric(row.validationMetrics.rmse)}
                        </td>
                        <td className="px-3 py-2.5 font-mono text-slate-700">
                          {formatGbpMetric(row.testMetrics.mae)}
                        </td>
                        <td className="px-3 py-2.5 font-mono text-slate-700">
                          {formatGbpMetric(row.testMetrics.rmse)}
                        </td>
                        <td className="px-3 py-2.5 font-mono text-slate-700">
                          {row.testMetrics.mapePercent != null
                            ? `${row.testMetrics.mapePercent.toFixed(2)}%`
                            : 'N/A'}
                        </td>
                        <td className="px-3 py-2.5 font-mono font-semibold text-slate-900">
                          {formatGbpMetric(row.walkForwardMetrics.rmse)}
                        </td>
                        <td className="px-3 py-2.5">
                          {row.isSelected ? (
                            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800">
                              <Award className="h-3 w-3" /> Selected (Best WF RMSE)
                            </span>
                          ) : row.beatsBaselineOnTest ? (
                            <span className="rounded-full bg-sky-100 px-2 py-0.5 text-[11px] font-medium text-sky-800">
                              Beats Test Baseline
                            </span>
                          ) : (
                            <span className="text-slate-400">Evaluated</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Expected Cash-Flow Trend & Business Backtest / Feature Importances */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-base font-semibold text-slate-900">
                Expected Cash-Flow Trend (Forecast Horizon)
              </h2>
              <p className="mt-1 text-xs text-slate-500">
                Predicted inflows combined with trailing 3-month cash outflow estimate
                to project indicative net cash movement.
              </p>

              {cashFlowTrendData.length > 0 ? (
                <div className="mt-4 h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <ComposedChart data={cashFlowTrendData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="monthLabel" tick={{ fontSize: 11 }} />
                      <YAxis
                        tickFormatter={(v) => formatCompactInr(Number(v))}
                        tick={{ fontSize: 11 }}
                        width={76}
                      />
                      <Tooltip
                        formatter={(val, name) => [
                          formatInr(Number(val)),
                          String(name),
                        ]}
                      />
                      <Legend wrapperStyle={{ fontSize: 12 }} />
                      <Bar
                        dataKey="predictedRevenue"
                        name="Forecast Inflow (Revenue)"
                        fill="#0EA5E9"
                        radius={[4, 4, 0, 0]}
                      />
                      <Bar
                        dataKey="expectedExpenses"
                        name="Estimated Outflow Baseline"
                        fill="#94A3B8"
                        radius={[4, 4, 0, 0]}
                      />
                      <Line
                        type="monotone"
                        dataKey="expectedNetCash"
                        name="Expected Net Cash"
                        stroke="#10B981"
                        strokeWidth={2.5}
                      />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <p className="py-10 text-center text-sm text-slate-500">
                  Insufficient history for forward cash-flow projection.
                </p>
              )}
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-base font-semibold text-slate-900">
                Business Backtest Summary &amp; Causal Feature Importances
              </h2>
              {evaluation ? (
                <div className="mt-3 space-y-4">
                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div className="rounded-xl bg-slate-50 p-3">
                      <div className="text-slate-500">Business ML MAE / RMSE</div>
                      <div className="mt-1 font-semibold text-slate-900">
                        {formatInr(evaluation.modelMae)} /{' '}
                        {formatInr(evaluation.modelRmse)}
                      </div>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <div className="text-slate-500">Business Baseline MAE / RMSE</div>
                      <div className="mt-1 font-semibold text-slate-900">
                        {formatInr(evaluation.baselineMae)} /{' '}
                        {formatInr(evaluation.baselineRmse)}
                      </div>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <div className="text-slate-500">UCI Training Window</div>
                      <div className="mt-1 font-semibold text-slate-900">
                        {evaluation.trainingPeriod}
                      </div>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3">
                      <div className="text-slate-500">Business Backtest Window</div>
                      <div className="mt-1 font-semibold text-slate-900">
                        {evaluation.validationPeriod}
                      </div>
                    </div>
                  </div>

                  {featureWeightEntries.length > 0 && (
                    <div>
                      <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                        Causal Model Feature Importances
                      </h3>
                      <div className="space-y-1.5">
                        {featureWeightEntries.map(([name, val]) => (
                          <div
                            key={name}
                            className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-1.5 text-xs"
                          >
                            <span className="font-mono text-slate-700">{name}</span>
                            <span className="font-semibold text-slate-900">
                              {(val * 100).toFixed(1)}%
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-800">
                  <div className="flex items-center gap-2 font-semibold">
                    <AlertTriangle className="h-4 w-4" />
                    Causal Backtest Not Evaluated
                  </div>
                  <p className="mt-1">
                    At least 6 monthly observations are required to apply the saved
                    UCI ML model with full 3-month causal lookback lags.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Limitations & Responsible ML Disclosure */}
          <div className="rounded-2xl border border-amber-200 bg-amber-50/70 p-6">
            <div className="flex items-center gap-2 text-sm font-semibold text-amber-900">
              <ShieldAlert className="h-4 w-4" />
              Data Sufficiency, Dataset Limitations &amp; Responsible Use Disclosure
            </div>
            <ul className="mt-2 list-disc space-y-1.5 pl-5 text-xs text-amber-900/90">
              {data.limitations.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}
