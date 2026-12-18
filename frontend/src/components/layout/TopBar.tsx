import { useState } from 'react';
import { Bell, ChevronDown, HelpCircle, Menu } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { ChartHorizon } from '@/types/dashboard';

interface TopBarProps {
  sectionLabel: string;
  pageLabel: string;
  showDateRange?: boolean;
  onOpenMobileNav: () => void;
}

export function TopBar({
  sectionLabel,
  pageLabel,
  showDateRange = false,
  onOpenMobileNav,
}: TopBarProps) {
  const {
    businesses,
    selectedBusiness,
    fallbackProfile,
    setSelectedBusinessId,
    fiscalYear,
    setFiscalYear,
    horizon,
    setHorizon,
    apiConnected,
    warningBadgeCount,
  } = useDemoWorkspace();

  const [showAlerts, setShowAlerts] = useState(false);
  const [showHelp, setShowHelp] = useState(false);

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-6 lg:px-8">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileNav}
          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50 lg:hidden"
          aria-label="Open navigation menu"
        >
          <Menu className="h-4 w-4" />
        </button>
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-500">{sectionLabel}</span>
          <span className="text-slate-300">/</span>
          <span className="font-semibold text-slate-900">{pageLabel}</span>
        </div>
      </div>

      <div className="relative flex items-center gap-2.5">
        {/* Business selector */}
        <div className="relative hidden sm:block">
          <select
            aria-label="Select business"
            value={selectedBusiness.id}
            onChange={(e) => setSelectedBusinessId(e.target.value)}
            className="appearance-none rounded-lg border border-slate-200 bg-white py-1.5 pl-3.5 pr-8 text-xs font-medium text-slate-700 shadow-sm transition hover:border-slate-300 focus:border-blue-500 focus:outline-none"
          >
            {businesses.map((b) => (
              <option key={b.id} value={b.id}>
                {b.name}
              </option>
            ))}
          </select>
          <ChevronDown className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
        </div>

        {/* Fiscal Year selector */}
        <div className="relative hidden md:block">
          <select
            aria-label="Select fiscal year"
            value={fiscalYear}
            onChange={(e) => setFiscalYear(e.target.value)}
            className="appearance-none rounded-lg border border-slate-200 bg-white py-1.5 pl-3.5 pr-8 text-xs font-medium text-slate-700 transition hover:border-slate-300 focus:border-blue-500 focus:outline-none"
          >
            <option value="FY 2025-26">FY 2025-26</option>
            <option value="FY 2024-25">FY 2024-25</option>
          </select>
          <ChevronDown className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
        </div>

        {/* Date range selector (shown on Overview) */}
        {showDateRange && (
          <div className="relative hidden lg:block">
            <select
              aria-label="Select date range"
              value={horizon}
              onChange={(e) => setHorizon(e.target.value as ChartHorizon)}
              className="appearance-none rounded-lg border border-slate-200 bg-white py-1.5 pl-3.5 pr-8 text-xs font-medium text-slate-700 transition hover:border-slate-300 focus:border-blue-500 focus:outline-none"
            >
              <option value="6m">Jul 2026 – Dec 2026</option>
              <option value="12m">Jan 2026 – Dec 2026</option>
              <option value="fy">Apr 2026 – Dec 2026</option>
            </select>
            <ChevronDown className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
          </div>
        )}

        {/* Notifications bell */}
        <button
          type="button"
          onClick={() => {
            setShowAlerts((prev) => !prev);
            setShowHelp(false);
          }}
          className="relative flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50"
          aria-label="Toggle alerts"
        >
          <Bell className="h-4 w-4" />
          {warningBadgeCount > 0 && (
            <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-rose-500" />
          )}
        </button>

        {/* Help / Prototype Disclosure */}
        <button
          type="button"
          onClick={() => {
            setShowHelp((prev) => !prev);
            setShowAlerts(false);
          }}
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50"
          aria-label="Prototype information"
        >
          <HelpCircle className="h-4 w-4" />
        </button>

        {/* Avatar */}
        <Link
          to="/auth"
          title={`${selectedBusiness.ownerFirstName} — Account & Sign In`}
          className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-600 text-xs font-semibold text-white transition hover:bg-blue-700"
        >
          {selectedBusiness.ownerInitials}
        </Link>

        {/* Notifications popover */}
        {showAlerts && (
          <div className="absolute right-0 top-12 z-30 w-80 rounded-xl border border-slate-200 bg-white p-4 shadow-lg">
            <div className="mb-2 flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Early Warnings ({warningBadgeCount})
              </span>
              <Link
                to="/early-warnings"
                onClick={() => setShowAlerts(false)}
                className="text-xs font-medium text-blue-600 hover:underline"
              >
                View all
              </Link>
            </div>
            <ul className="space-y-2">
              {fallbackProfile.warnings.map((w) => (
                <li
                  key={w.id}
                  className="rounded-lg border border-slate-100 bg-slate-50 p-2.5 text-xs"
                >
                  <div className="font-semibold text-slate-800">{w.title}</div>
                  <div className="mt-0.5 text-slate-600">
                    {w.metric}: {w.observed}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Help / Disclaimer popover */}
        {showHelp && (
          <div className="absolute right-0 top-12 z-30 w-80 rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-600 shadow-lg">
            <div className="font-semibold text-slate-900">
              MSME Pulse — {apiConnected ? 'Live API Demo Mode' : 'Offline Demo Fallback'}
            </div>
            <p className="mt-1.5 leading-relaxed">
              Figures displayed here use synthetic demo data for prototype
              evaluation. Credit-readiness scores are indicative only and are
              not an official credit bureau score or lending decision.
            </p>
          </div>
        )}
      </div>
    </header>
  );
}
