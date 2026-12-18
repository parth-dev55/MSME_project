import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import {
  fetchCashFlowAnalytics,
  fetchDashboard,
  fetchRevenueAnalytics,
  fetchRevenueForecast,
  fetchTransactions,
  fetchWorkingCapital,
  retrainRevenueForecast,
} from '@/services/endpoints/msmeApi';

export function useDashboardQuery() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: ['dashboard', selectedBusiness.id, dateRange.from, dateRange.to],
    queryFn: () =>
      fetchDashboard(selectedBusiness.id, dateRange.from, dateRange.to),
    enabled: apiConnected,
  });
}

export function useRevenueAnalyticsQuery() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: [
      'analytics',
      'revenue',
      selectedBusiness.id,
      dateRange.from,
      dateRange.to,
    ],
    queryFn: () =>
      fetchRevenueAnalytics(selectedBusiness.id, dateRange.from, dateRange.to),
    enabled: apiConnected,
  });
}

export function useCashFlowAnalyticsQuery() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: [
      'analytics',
      'cash-flow',
      selectedBusiness.id,
      dateRange.from,
      dateRange.to,
    ],
    queryFn: () =>
      fetchCashFlowAnalytics(selectedBusiness.id, dateRange.from, dateRange.to),
    enabled: apiConnected,
  });
}

export function useTransactionsQuery(
  direction: 'IN' | 'OUT' | undefined,
  page: number,
  size = 10
) {
  const { selectedBusiness, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: ['transactions', selectedBusiness.id, direction ?? 'ALL', page, size],
    queryFn: () =>
      fetchTransactions(selectedBusiness.id, direction, page, size),
    enabled: apiConnected,
  });
}

export function useWorkingCapitalQuery(asOf?: string) {
  const { selectedBusiness, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: ['analytics', 'working-capital', selectedBusiness.id, asOf ?? 'default'],
    queryFn: () => fetchWorkingCapital(selectedBusiness.id, asOf),
    enabled: apiConnected,
  });
}

export function useRevenueForecastQuery(horizonMonths = 3) {
  const { selectedBusiness, apiConnected } = useDemoWorkspace();
  return useQuery({
    queryKey: ['forecast', 'revenue', selectedBusiness.id, horizonMonths],
    queryFn: () => fetchRevenueForecast(selectedBusiness.id, horizonMonths),
    enabled: apiConnected,
  });
}

export function useRetrainRevenueForecastMutation() {
  const { selectedBusiness } = useDemoWorkspace();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (horizonMonths: number) =>
      retrainRevenueForecast(selectedBusiness.id, horizonMonths),
    onSuccess: (updated, horizonMonths) => {
      queryClient.setQueryData(
        ['forecast', 'revenue', selectedBusiness.id, horizonMonths],
        updated,
      );
      void queryClient.invalidateQueries({
        queryKey: ['forecast', 'revenue', selectedBusiness.id],
      });
    },
  });
}
