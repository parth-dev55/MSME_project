import { useState } from 'react';
import { ArrowLeft, RotateCcw } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';

export function BusinessProfilePage() {
  const { selectedBusiness, apiConnected, resetDemoDataset } = useDemoWorkspace();
  const [resetting, setResetting] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const handleReset = async () => {
    setResetting(true);
    setNotice(null);
    try {
      await resetDemoDataset();
      setNotice('Demo dataset reset cleanly to baseline synthetic records.');
    } finally {
      setResetting(false);
    }
  };

  return (
    <AppLayout sectionLabel="Management" pageLabel="Business Profile">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Business Profile
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            MSME profile configuration and synthetic demo reset controls.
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

      <section className="mt-6 max-w-2xl rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <dl className="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
          <div>
            <dt className="text-xs text-slate-500">Business Name</dt>
            <dd className="mt-1 font-semibold text-slate-900">
              {selectedBusiness.name}
            </dd>
          </div>
          <div>
            <dt className="text-xs text-slate-500">Industry</dt>
            <dd className="mt-1 font-semibold text-slate-900">
              {selectedBusiness.industry}
            </dd>
          </div>
          <div>
            <dt className="text-xs text-slate-500">Reporting Currency</dt>
            <dd className="mt-1 font-semibold text-slate-900">
              {selectedBusiness.currency}
            </dd>
          </div>
          <div>
            <dt className="text-xs text-slate-500">Mode</dt>
            <dd className="mt-1 font-semibold text-blue-700">
              {selectedBusiness.isDemo ? 'Synthetic Demo MSME' : 'Custom MSME'}
            </dd>
          </div>
        </dl>

        {apiConnected && (
          <div className="mt-6 border-t border-slate-100 pt-5">
            {notice && (
              <div className="mb-3 rounded-lg bg-emerald-50 px-3 py-2 text-xs font-medium text-emerald-800">
                {notice}
              </div>
            )}
            <button
              type="button"
              disabled={resetting}
              onClick={() => void handleReset()}
              className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              {resetting ? 'Resetting...' : 'Reset Demo Dataset'}
            </button>
          </div>
        )}
      </section>
    </AppLayout>
  );
}
