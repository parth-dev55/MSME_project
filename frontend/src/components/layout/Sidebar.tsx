import { NavLink } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  Banknote,
  Building2,
  CloudUpload,
  FileBarChart2,
  FileText,
  LayoutGrid,
  ShieldAlert,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  TrendingUp,
  Wallet,
  X,
} from 'lucide-react';
import type { ComponentType } from 'react';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';

interface NavItem {
  label: string;
  to: string;
  icon: ComponentType<{ className?: string }>;
  badgeCount?: number;
}

interface NavSection {
  title: string;
  items: NavItem[];
}

interface SidebarProps {
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

export function Sidebar({ mobileOpen, onCloseMobile }: SidebarProps) {
  const { selectedBusiness } = useDemoWorkspace();
  const warningCount = selectedBusiness.warnings.length;

  const sections: NavSection[] = [
    {
      title: 'OVERVIEW',
      items: [{ label: 'Dashboard', to: '/dashboard', icon: LayoutGrid }],
    },
    {
      title: 'BUSINESS INTELLIGENCE',
      items: [
        {
          label: 'Financial Analytics',
          to: '/financial-analytics',
          icon: FileBarChart2,
        },
        { label: 'Cash Flow Analysis', to: '/cash-flow', icon: Banknote },
        { label: 'Revenue Forecast', to: '/revenue-forecast', icon: TrendingUp },
        { label: 'Working Capital', to: '/working-capital', icon: Wallet },
      ],
    },
    {
      title: 'CREDIT & RISK',
      items: [
        { label: 'Credit Readiness', to: '/credit-readiness', icon: ShieldCheck },
        { label: 'Risk Monitoring', to: '/risk-monitoring', icon: ShieldAlert },
        {
          label: 'Early Warnings',
          to: '/early-warnings',
          icon: AlertTriangle,
          badgeCount: warningCount,
        },
      ],
    },
    {
      title: 'INTELLIGENCE',
      items: [
        { label: 'AI Business Advisor', to: '/ai-advisor', icon: Sparkles },
        {
          label: 'What-if Simulator',
          to: '/what-if-simulator',
          icon: SlidersHorizontal,
        },
      ],
    },
    {
      title: 'MANAGEMENT',
      items: [
        { label: 'Data Uploads', to: '/data-upload', icon: CloudUpload },
        { label: 'Financial Reports', to: '/reports', icon: FileText },
        { label: 'Business Profile', to: '/business-profile', icon: Building2 },
      ],
    },
  ];

  const navContent = (
    <div className="flex h-full flex-col bg-white">
      <div className="flex h-16 items-center justify-between border-b border-slate-200 px-5">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600 text-white shadow-sm">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <div className="text-[15px] font-bold leading-tight text-slate-900">
              MSME Pulse
            </div>
            <div className="text-[11px] font-medium text-slate-500">
              Financial Intelligence
            </div>
          </div>
        </div>
        <button
          type="button"
          onClick={onCloseMobile}
          className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 lg:hidden"
          aria-label="Close navigation menu"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-5">
        {sections.map((section) => (
          <div key={section.title}>
            <p className="mb-1.5 px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              {section.title}
            </p>
            <ul className="space-y-0.5">
              {section.items.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      onClick={onCloseMobile}
                      className={({ isActive }) =>
                        [
                          'flex items-center justify-between rounded-lg px-3 py-2 text-[13.5px] transition-colors',
                          isActive
                            ? 'bg-blue-50 font-medium text-blue-700'
                            : 'font-normal text-slate-600 hover:bg-slate-50 hover:text-slate-900',
                        ].join(' ')
                      }
                    >
                      <span className="flex items-center gap-3">
                        <Icon className="h-4 w-4 shrink-0" />
                        <span>{item.label}</span>
                      </span>
                      {typeof item.badgeCount === 'number' &&
                        item.badgeCount > 0 && (
                          <span className="inline-flex h-5 min-w-[20px] items-center justify-center rounded-full bg-rose-100 px-1.5 text-[11px] font-semibold text-rose-600">
                            {item.badgeCount}
                          </span>
                        )}
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
    </div>
  );

  return (
    <>
      {/* Desktop sidebar */}
      <aside className="hidden w-64 shrink-0 border-r border-slate-200 bg-white lg:block">
        {navContent}
      </aside>

      {/* Mobile overlay drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/30"
            onClick={onCloseMobile}
          />
          <aside className="relative z-50 w-64 border-r border-slate-200 bg-white shadow-xl">
            {navContent}
          </aside>
        </div>
      )}
    </>
  );
}
