import { useQuery } from '@tanstack/react-query';
import { AlertTriangle, Info, ShieldAlert } from 'lucide-react';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { httpClient } from '@/services/api/httpClient';
import { RiskAlertApiDto } from '@/types/api';

const SEVERITY_STYLE = {
  CRITICAL: 'border-rose-200 bg-rose-50/60 text-rose-800',
  WARNING: 'border-amber-200 bg-amber-50/60 text-amber-800',
  INFO: 'border-blue-200 bg-blue-50/60 text-blue-800',
};

export function EarlyWarningsPage() {
  const { selectedBusiness, fallbackProfile, dateRange, apiConnected } =
    useDemoWorkspace();

  const { data } = useQuery({
    queryKey: ['alerts', selectedBusiness.id, dateRange.from, dateRange.to],
    queryFn: async () => {
      const res = await httpClient.get<RiskAlertApiDto[]>(
        `/businesses/${selectedBusiness.id}/alerts`,
        { params: { from: dateRange.from, to: dateRange.to } }
      );
      return res.data;
    },
    enabled: apiConnected,
  });

  const alerts =
    data?.map((a) => ({
      id: a.id,
      severity: a.severity,
      title: a.explanation,
      metric: a.metricName,
      observed: a.observedValue,
      threshold: a.thresholdValue,
      action: a.suggestedAction,
    })) ?? fallbackProfile.warnings;

  return (
    <AppLayout sectionLabel="Credit & Risk" pageLabel="Early Warnings">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Early Warnings</h1>
        <p className="mt-1 text-sm text-slate-500">
          Rule-based risk signals evaluated for {selectedBusiness.name}.
        </p>
      </div>

      <div className="mt-6 space-y-4">
        {alerts.map((alert) => (
          <article
            key={alert.id}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2.5">
                {alert.severity === 'CRITICAL' ? (
                  <ShieldAlert className="h-5 w-5 text-rose-600" />
                ) : alert.severity === 'WARNING' ? (
                  <AlertTriangle className="h-5 w-5 text-amber-600" />
                ) : (
                  <Info className="h-5 w-5 text-blue-600" />
                )}
                <h2 className="text-base font-semibold text-slate-900">
                  {alert.metric}
                </h2>
              </div>
              <span
                className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${SEVERITY_STYLE[alert.severity]}`}
              >
                {alert.severity}
              </span>
            </div>

            <p className="mt-2 text-sm text-slate-600">{alert.title}</p>

            <div className="mt-3 grid grid-cols-1 gap-3 text-xs text-slate-600 sm:grid-cols-2">
              <div>
                <span className="font-medium text-slate-400">Observed:</span>{' '}
                <strong className="text-slate-800">{alert.observed}</strong>
              </div>
              <div>
                <span className="font-medium text-slate-400">Threshold:</span>{' '}
                {alert.threshold}
              </div>
            </div>

            <p className="mt-3 rounded-lg bg-slate-50 px-3.5 py-2 text-xs text-slate-700">
              <strong>Suggested action:</strong> {alert.action}
            </p>
          </article>
        ))}
      </div>
    </AppLayout>
  );
}
