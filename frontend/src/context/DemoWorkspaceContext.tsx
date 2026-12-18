import { createContext, ReactNode, useContext, useState } from 'react';
import { DEMO_BUSINESSES } from '@/features/analytics/demoDashboardData';
import { ChartHorizon, DemoBusinessProfile } from '@/types/dashboard';

interface DemoWorkspaceContextValue {
  businesses: DemoBusinessProfile[];
  selectedBusiness: DemoBusinessProfile;
  setSelectedBusinessId: (id: string) => void;
  fiscalYear: string;
  setFiscalYear: (fy: string) => void;
  horizon: ChartHorizon;
  setHorizon: (horizon: ChartHorizon) => void;
  dateRangeLabel: string;
}

const HORIZON_RANGE_LABELS: Record<ChartHorizon, string> = {
  '6m': 'Jul 2026 – Dec 2026',
  '12m': 'Jan 2026 – Dec 2026',
  fy: 'Apr 2026 – Dec 2026',
};

const DemoWorkspaceContext = createContext<DemoWorkspaceContextValue | undefined>(
  undefined
);

export function DemoWorkspaceProvider({ children }: { children: ReactNode }) {
  const [selectedBusinessId, setSelectedBusinessId] = useState(
    DEMO_BUSINESSES[0].id
  );
  const [fiscalYear, setFiscalYear] = useState('FY 2025-26');
  const [horizon, setHorizon] = useState<ChartHorizon>('6m');

  const selectedBusiness =
    DEMO_BUSINESSES.find((b) => b.id === selectedBusinessId) ??
    DEMO_BUSINESSES[0];

  return (
    <DemoWorkspaceContext.Provider
      value={{
        businesses: DEMO_BUSINESSES,
        selectedBusiness,
        setSelectedBusinessId,
        fiscalYear,
        setFiscalYear,
        horizon,
        setHorizon,
        dateRangeLabel: HORIZON_RANGE_LABELS[horizon],
      }}
    >
      {children}
    </DemoWorkspaceContext.Provider>
  );
}

export function useDemoWorkspace(): DemoWorkspaceContextValue {
  const ctx = useContext(DemoWorkspaceContext);
  if (!ctx) {
    throw new Error('useDemoWorkspace must be used within DemoWorkspaceProvider');
  }
  return ctx;
}
