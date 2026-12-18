import { Link } from 'react-router-dom';
import { ScoreRingGauge } from '@/components/charts/ScoreRingGauge';
import { CreditReadinessSummary } from '@/types/dashboard';

export function CreditReadinessCard({
  readiness,
}: {
  readiness: CreditReadinessSummary;
}) {
  return (
    <section className="flex h-full flex-col justify-between rounded-xl border border-slate-200/90 bg-white p-6 shadow-sm">
      <div>
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              Credit Readiness
            </h2>
            <p className="text-xs text-slate-500">
              Explainable MSME health index
            </p>
          </div>
          <span className="shrink-0 rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
            {readiness.statusLabel}
          </span>
        </div>

        <div className="mt-5 flex flex-col items-center gap-5 rounded-xl border border-slate-200/80 bg-slate-50/70 p-5 sm:flex-row">
          <ScoreRingGauge
            score={readiness.score}
            maxScore={readiness.maxScore}
          />
          <div>
            <h3 className="text-base font-bold leading-snug text-slate-900">
              {readiness.headline}
            </h3>
            <p className="mt-1.5 text-[13px] leading-relaxed text-slate-600">
              {readiness.summary}
            </p>
          </div>
        </div>
      </div>

      <div className="mt-4 space-y-2.5 border-t border-slate-100 pt-4">
        <div className="flex items-center justify-between text-xs">
          <span className="font-medium text-slate-500">Data Completeness</span>
          <span className="font-semibold text-slate-800">
            {readiness.dataCompleteness}%
          </span>
        </div>
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-blue-600"
            style={{ width: `${readiness.dataCompleteness}%` }}
          />
        </div>
        <div className="flex items-center justify-between pt-1 text-[11px] text-slate-500">
          <span>{readiness.disclaimer}</span>
          <Link
            to="/credit-readiness"
            className="ml-2 shrink-0 font-semibold text-blue-600 hover:underline"
          >
            Factors →
          </Link>
        </div>
      </div>
    </section>
  );
}
