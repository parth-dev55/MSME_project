import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { httpClient } from '@/services/api/httpClient';

interface RecommendationResp {
  provider: string;
  aiEnhanced: boolean;
  items: {
    id: string;
    category: string;
    priority: string;
    title: string;
    rationale: string;
    suggestedAction: string;
    metricReference: string;
  }[];
  limitations: string[];
}

export function AiAdvisorPage() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  const { data } = useQuery({
    queryKey: ['recommendations', selectedBusiness.id, dateRange.from, dateRange.to],
    queryFn: async () => {
      const res = await httpClient.get<RecommendationResp>(
        `/businesses/${selectedBusiness.id}/recommendations`,
        { params: { from: dateRange.from, to: dateRange.to } }
      );
      return res.data;
    },
    enabled: apiConnected,
  });

  const items = data?.items ?? [
    {
      id: 'fallback-1',
      category: 'RECEIVABLES',
      priority: 'HIGH',
      title: 'Accelerate overdue invoice collections',
      rationale: '₹1,55,000 across 4 overdue invoices is tying up working capital.',
      suggestedAction: 'Send payment reminders and prioritize top 3 overdue buyers.',
      metricReference: 'Overdue Receivables: ₹1,55,000',
    },
  ];

  return (
    <AppLayout sectionLabel="Intelligence" pageLabel="AI Business Advisor">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900">
              AI Business Advisor
            </h1>
            <span className="inline-flex items-center gap-1 rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
              <Sparkles className="h-3.5 w-3.5" />
              {data?.provider ?? 'DETERMINISTIC_RULES'}
            </span>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Practical improvement actions anchored strictly to verified metrics
            for {selectedBusiness.name}.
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

      <div className="mt-6 space-y-4">
        {items.map((item) => (
          <article
            key={item.id}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-slate-900">
                {item.title}
              </h2>
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-700">
                {item.priority} &middot; {item.metricReference}
              </span>
            </div>
            <p className="mt-2 text-sm text-slate-600">{item.rationale}</p>
            <div className="mt-3 rounded-lg bg-blue-50/70 px-3.5 py-2.5 text-xs text-blue-900">
              <strong>Recommended step:</strong> {item.suggestedAction}
            </div>
          </article>
        ))}
      </div>
    </AppLayout>
  );
}
