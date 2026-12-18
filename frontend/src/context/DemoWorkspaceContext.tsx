import {
  createContext,
  ReactNode,
  useContext,
  useEffect,
  useState,
} from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { DEMO_BUSINESSES } from '@/features/analytics/demoDashboardData';
import { setAuthToken } from '@/services/api/httpClient';
import {
  fetchBusinesses,
  postDemoLogin,
  reloadDemoData,
} from '@/services/endpoints/msmeApi';
import { BusinessDto } from '@/types/api';
import { ChartHorizon, DemoBusinessProfile } from '@/types/dashboard';

export interface ActiveBusinessSummary {
  id: string;
  name: string;
  industry: string;
  ownerFirstName: string;
  ownerInitials: string;
  currency: string;
  isDemo: boolean;
}

interface DemoWorkspaceContextValue {
  businesses: ActiveBusinessSummary[];
  selectedBusiness: ActiveBusinessSummary;
  fallbackProfile: DemoBusinessProfile;
  setSelectedBusinessId: (id: string) => void;
  fiscalYear: string;
  setFiscalYear: (fy: string) => void;
  horizon: ChartHorizon;
  setHorizon: (horizon: ChartHorizon) => void;
  dateRange: { from: string; to: string; label: string };
  apiConnected: boolean;
  authLoading: boolean;
  warningBadgeCount: number;
  setWarningBadgeCount: (count: number) => void;
  resetDemoDataset: () => Promise<void>;
}

const HORIZON_RANGES: Record<
  ChartHorizon,
  { from: string; to: string; label: string }
> = {
  '6m': { from: '2026-07-01', to: '2026-12-31', label: 'Jul 2026 – Dec 2026' },
  '12m': { from: '2026-01-01', to: '2026-12-31', label: 'Jan 2026 – Dec 2026' },
  fy: { from: '2026-04-01', to: '2026-12-31', label: 'Apr 2026 – Dec 2026' },
};

const DemoWorkspaceContext = createContext<DemoWorkspaceContextValue | undefined>(
  undefined
);

function mapBusinessToSummary(b: BusinessDto): ActiveBusinessSummary {
  return {
    id: b.id,
    name: b.name,
    industry: b.industry,
    ownerFirstName: 'Rahul',
    ownerInitials: 'RS',
    currency: b.currency || 'INR',
    isDemo: b.isDemo,
  };
}

export function DemoWorkspaceProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [apiConnected, setApiConnected] = useState(false);
  const [authLoading, setAuthLoading] = useState(true);
  const [remoteBusinesses, setRemoteBusinesses] = useState<
    ActiveBusinessSummary[]
  >([]);
  const [selectedBusinessId, setSelectedBusinessId] = useState<string>(
    DEMO_BUSINESSES[0].id
  );
  const [fiscalYear, setFiscalYear] = useState('FY 2025-26');
  const [horizon, setHorizon] = useState<ChartHorizon>('6m');
  const [warningBadgeCount, setWarningBadgeCount] = useState<number>(3);

  useEffect(() => {
    let active = true;
    async function initDemoSession() {
      try {
        const auth = await postDemoLogin();
        setAuthToken(auth.accessToken);
        const page = await fetchBusinesses();
        if (!active) return;

        if (page.items.length > 0) {
          const mapped = page.items.map(mapBusinessToSummary);
          setRemoteBusinesses(mapped);
          setSelectedBusinessId(mapped[0].id);
          setApiConnected(true);
        }
      } catch {
        if (active) {
          setApiConnected(false);
        }
      } finally {
        if (active) {
          setAuthLoading(false);
        }
      }
    }
    void initDemoSession();
    return () => {
      active = false;
    };
  }, []);

  const fallbackSummaries: ActiveBusinessSummary[] = DEMO_BUSINESSES.map(
    (b) => ({
      id: b.id,
      name: b.name,
      industry: b.industry,
      ownerFirstName: b.ownerFirstName,
      ownerInitials: b.ownerInitials,
      currency: 'INR',
      isDemo: true,
    })
  );

  const businesses =
    apiConnected && remoteBusinesses.length > 0
      ? remoteBusinesses
      : fallbackSummaries;

  const selectedBusiness =
    businesses.find((b) => b.id === selectedBusinessId) ?? businesses[0];

  const fallbackProfile =
    DEMO_BUSINESSES.find((b) =>
      selectedBusiness.name.toLowerCase().includes('kaveri')
        ? b.id === 'kaveri-engineering'
        : b.id === 'apex-precision'
    ) ?? DEMO_BUSINESSES[0];

  const resetDemoDataset = async () => {
    if (!apiConnected) return;
    await reloadDemoData(selectedBusiness.id);
    await queryClient.invalidateQueries();
  };

  return (
    <DemoWorkspaceContext.Provider
      value={{
        businesses,
        selectedBusiness,
        fallbackProfile,
        setSelectedBusinessId,
        fiscalYear,
        setFiscalYear,
        horizon,
        setHorizon,
        dateRange: HORIZON_RANGES[horizon],
        apiConnected,
        authLoading,
        warningBadgeCount,
        setWarningBadgeCount,
        resetDemoDataset,
      }}
    >
      {children}
    </DemoWorkspaceContext.Provider>
  );
}

export function useDemoWorkspace(): DemoWorkspaceContextValue {
  const ctx = useContext(DemoWorkspaceContext);
  if (!ctx) {
    throw new Error(
      'useDemoWorkspace must be used within DemoWorkspaceProvider'
    );
  }
  return ctx;
}
