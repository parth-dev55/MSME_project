import { ReactNode, useState } from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { TopBar } from '@/components/layout/TopBar';

interface AppLayoutProps {
  sectionLabel: string;
  pageLabel: string;
  showDateRange?: boolean;
  children: ReactNode;
}

export function AppLayout({
  sectionLabel,
  pageLabel,
  showDateRange = false,
  children,
}: AppLayoutProps) {
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <Sidebar
        mobileOpen={mobileNavOpen}
        onCloseMobile={() => setMobileNavOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar
          sectionLabel={sectionLabel}
          pageLabel={pageLabel}
          showDateRange={showDateRange}
          onOpenMobileNav={() => setMobileNavOpen(true)}
        />
        <main className="flex-1 p-5 sm:p-6 lg:p-8">{children}</main>
      </div>
    </div>
  );
}
