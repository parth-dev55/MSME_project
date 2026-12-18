import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { ScoreRingGauge } from '@/components/charts/ScoreRingGauge';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { httpClient } from '@/services/api/httpClient';
import { ReadinessAssessmentApiDto } from '@/types/api';

const STATUS_BADGE: Record<string, string> = {
  GOOD: 'bg-emerald-100 text-emerald-700',
  NEEDS_ATTENTION: 'bg-amber-100 text-amber-800',
  CRITICAL: 'bg-rose-100 text-rose-700',
  NOT_AVAILABLE: 'bg-slate-100 text-slate-600',
};

export function CreditReadinessPage() {
  const { selectedBusiness, fallbackProfile, dateRange, apiConnected } =
    useDemoWorkspace();

  const { data } = useQuery({
    queryKey: ['assessment', selectedBusiness.id, dateRange.from, dateRange.to],
    queryFn: async () => {
      const res = await httpClient.get<ReadinessAssessmentApiDto>(
        `/businesses/${selectedBusiness.id}/assessments/latest`,
        { params: { from: dateRange.from, to: dateRange.to } }
      );
      return res.data;
    },
    enabled: apiConnected,
  });

  const readiness = data
    ? {
        score: data.score ?? 0,
        maxScore: 100,
        statusLabel: data.statusLabel,
        headline: data.headline,
        summary: data.summary,
        disclaimer:
          data.limitations[data.limitations.length - 1] ??
          fallbackProfile.readiness.disclaimer,
        dataCompleteness: data.dataCompleteness,
        factors: data.factors,
      }
    : fallbackProfile.readiness;

  return (
    <AppLayout sectionLabel="Credit & Risk" pageLabel="Credit Readiness">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Indicative Credit Readiness
          </h1>
          <p className="mt-1 text-sm text-slate-500">{readiness.disclaimer}</p>
        </div>
        <Link
          to="/dashboard"
          className="self-start rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          Back to Overview
        </Link>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-4">
          <div className="flex items-center justify-between">
            <span className="text-sm font-semibold text-slate-900">
              Prototype Index
            </span>
            <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
              {readiness.statusLabel}
            </span>
          </div>
          <div className="mt-6 flex flex-col items-center text-center">
            <ScoreRingGauge
              score={readiness.score}
              maxScore={readiness.maxScore}
            />
            <h2 className="mt-4 text-lg font-bold text-slate-900">
              {readiness.headline}
            </h2>
            <p className="mt-1 text-sm text-slate-600">{readiness.summary}</p>
          </div>
          <div className="mt-6 border-t border-slate-100 pt-4 text-xs text-slate-500">
            Data Completeness:{' '}
            <strong className="text-slate-800">
              {readiness.dataCompleteness}%
            </strong>{' '}
            (Missing dimensions are marked <code>NOT_AVAILABLE</code> rather
            than penalized.)
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-8">
          <h2 className="text-lg font-semibold text-slate-900">
            Weighted Factor Breakdown
          </h2>
          <div className="mt-4 space-y-3">
            {readiness.factors.map((factor) => (
              <div
                key={factor.name}
                className="rounded-xl border border-slate-200/80 bg-slate-50/50 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-semibold text-slate-900">
                    {factor.label}
                  </div>
                  <div className="flex items-center gap-2.5">
                    <span className="text-xs font-semibold text-slate-700">
                      {factor.score === null
                        ? `N/A / ${factor.weight}`
                        : `${factor.score} / ${factor.weight}`}
                    </span>
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                        STATUS_BADGE[factor.status] ?? STATUS_BADGE.NOT_AVAILABLE
                      }`}
                    >
                      {factor.status}
                    </span>
                  </div>
                </div>
                <p className="mt-1 text-xs text-slate-600">
                  {factor.explanation}
                </p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </AppLayout>
  );
}
