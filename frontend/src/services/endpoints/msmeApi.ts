import { httpClient } from '@/services/api/httpClient';
import {
  AuthResponse,
  BusinessDto,
  CashFlowAnalyticsApiResponse,
  CsvImportApiResponse,
  DashboardApiResponse,
  PagedResponse,
  RevenueAnalyticsApiResponse,
  RevenueForecastApiResponse,
  TransactionApiDto,
  WorkingCapitalApiResponse,
} from '@/types/api';
import { UploadCategory } from '@/types/ingestion';

export async function postDemoLogin(): Promise<AuthResponse> {
  const { data } = await httpClient.post<AuthResponse>('/auth/demo');
  return data;
}

export async function fetchBusinesses(): Promise<PagedResponse<BusinessDto>> {
  const { data } = await httpClient.get<PagedResponse<BusinessDto>>('/businesses');
  return data;
}

export async function fetchDashboard(
  businessId: string,
  from: string,
  to: string
): Promise<DashboardApiResponse> {
  const { data } = await httpClient.get<DashboardApiResponse>(
    `/businesses/${businessId}/dashboard`,
    { params: { from, to } }
  );
  return data;
}

export async function fetchRevenueAnalytics(
  businessId: string,
  from: string,
  to: string
): Promise<RevenueAnalyticsApiResponse> {
  const { data } = await httpClient.get<RevenueAnalyticsApiResponse>(
    `/businesses/${businessId}/analytics/revenue`,
    { params: { from, to } }
  );
  return data;
}

export async function fetchCashFlowAnalytics(
  businessId: string,
  from: string,
  to: string
): Promise<CashFlowAnalyticsApiResponse> {
  const { data } = await httpClient.get<CashFlowAnalyticsApiResponse>(
    `/businesses/${businessId}/analytics/cash-flow`,
    { params: { from, to } }
  );
  return data;
}

export async function fetchTransactions(
  businessId: string,
  direction: 'IN' | 'OUT' | undefined,
  page: number,
  size = 10
): Promise<PagedResponse<TransactionApiDto>> {
  const { data } = await httpClient.get<PagedResponse<TransactionApiDto>>(
    `/businesses/${businessId}/transactions`,
    { params: { direction, page, size } }
  );
  return data;
}

export async function fetchWorkingCapital(
  businessId: string,
  asOf?: string
): Promise<WorkingCapitalApiResponse> {
  const { data } = await httpClient.get<WorkingCapitalApiResponse>(
    `/businesses/${businessId}/analytics/working-capital`,
    { params: asOf ? { asOf } : undefined }
  );
  return data;
}

export async function fetchRevenueForecast(
  businessId: string,
  horizonMonths = 3
): Promise<RevenueForecastApiResponse> {
  const { data } = await httpClient.get<RevenueForecastApiResponse>(
    `/businesses/${businessId}/forecast/revenue`,
    { params: { horizonMonths } }
  );
  return data;
}

export async function retrainRevenueForecast(
  businessId: string,
  horizonMonths = 3
): Promise<RevenueForecastApiResponse> {
  const { data } = await httpClient.post<RevenueForecastApiResponse>(
    `/businesses/${businessId}/ml/forecast/train`,
    null,
    { params: { horizonMonths } }
  );
  return data;
}

export async function uploadCsvFile(
  businessId: string,
  category: UploadCategory,
  file: File
): Promise<CsvImportApiResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await httpClient.post<CsvImportApiResponse>(
    `/businesses/${businessId}/imports/${category}`,
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } }
  );
  return data;
}

export async function reloadDemoData(businessId: string): Promise<void> {
  await httpClient.post(`/businesses/${businessId}/demo-data/load`);
}
