import { ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';

interface SectionPlaceholderPageProps {
  sectionLabel: string;
  pageLabel: string;
  description: string;
}

export function SectionPlaceholderPage({
  sectionLabel,
  pageLabel,
  description,
}: SectionPlaceholderPageProps) {
  const { selectedBusiness } = useDemoWorkspace();

  return (
    <AppLayout sectionLabel={sectionLabel} pageLabel={pageLabel}>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{pageLabel}</h1>
          <p className="mt-1 text-sm text-slate-500">{description}</p>
        </div>
        <Link
          to="/dashboard"
          className="inline-flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
      </div>

      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-block rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
          {selectedBusiness.name} &middot; Demo Shell
        </span>
        <p className="mt-3 text-sm text-slate-600">
          This module route is wired into the application shell and ready to be
          connected to the Spring Boot <code>/api/v1</code> endpoints in the
          next implementation phase.
        </p>
      </section>
    </AppLayout>
  );
}
