export interface ValidationDetail {
  row?: number;
  field: string;
  reason: string;
}

export interface ApiErrorResponse {
  timestamp: string;
  status: number;
  code: string;
  message: string;
  path?: string;
  details?: ValidationDetail[];
}

export interface PagedResponse<T> {
  items: T[];
  page: number;
  size: number;
  totalElements: number;
  totalPages: number;
}

export interface UserDto {
  id: string;
  email: string;
  fullName: string;
  isDemo: boolean;
}

export interface AuthResponse {
  accessToken: string;
  tokenType: string;
  user: UserDto;
}

export interface BusinessDto {
  id: string;
  name: string;
  industry: string;
  businessType: string;
  currency: string;
  financialYearStart: number;
  isDemo: boolean;
  createdAt: string;
}

export interface MonthlyCashPointDto {
  monthKey: string;
  monthLabel: string;
  revenue: number;
  expenses: number;
  netCashMovement: number;
  cumulativeNetCash: number;
}

export interface CategoryBreakdownDto {
  category: string;
  amount: number;
  sharePercent: number;
}

export interface FactorScoreDto {
  name: string;
  label: string;
  weight: number;
  score: number | null;
  status: 'GOOD' | 'NEEDS_ATTENTION' | 'CRITICAL' | 'NOT_AVAILABLE';
  explanation: string;
}

export interface ReadinessAssessmentApiDto {
  assessmentType: string;
  assessmentVersion: string;
  score: number | null;
  band: string;
  statusLabel: string;
  headline: string;
  summary: string;
  dataCompleteness: number;
  periodStart: string;
  periodEnd: string;
  createdAt: string;
  factors: FactorScoreDto[];
  limitations: string[];
}

export interface RiskAlertApiDto {
  id: string;
  alertType: string;
  severity: 'INFO' | 'WARNING' | 'CRITICAL';
  metricName: string;
  observedValue: string;
  thresholdValue: string;
  explanation: string;
  suggestedAction: string;
  limitations: string;
}

export interface DashboardApiResponse {
  businessId: string;
  businessName: string;
  industry: string;
  currency: string;
  isSyntheticDemo: boolean;
  periodStart: string;
  periodEnd: string;
  lastUpdated: string;
  totalRevenue: number;
  revenueMomPercent: number | null;
  totalExpenses: number;
  expenseMomPercent: number | null;
  netCashMovement: number;
  outstandingReceivables: number;
  pendingInvoiceCount: number;
  workingCapitalProxy: number;
  monthlySeries: MonthlyCashPointDto[];
  readiness: ReadinessAssessmentApiDto;
  alerts: RiskAlertApiDto[];
}

export interface RevenueAnalyticsApiResponse {
  periodStart: string;
  periodEnd: string;
  currency: string;
  isSyntheticDemo: boolean;
  totalRevenue: number;
  totalExpenses: number;
  netCashMovement: number;
  expenseToRevenuePercent: number | null;
  revenueMomPercent: number | null;
  expenseMomPercent: number | null;
  monthlySeries: MonthlyCashPointDto[];
  revenueByCategory: CategoryBreakdownDto[];
  expenseByCategory: CategoryBreakdownDto[];
  methodologyNote: string;
}

export interface CounterpartySummaryDto {
  counterparty: string;
  totalAmount: number;
  transactionCount: number;
}

export interface CashFlowAnalyticsApiResponse {
  periodStart: string;
  periodEnd: string;
  currency: string;
  isSyntheticDemo: boolean;
  totalInflows: number;
  totalOutflows: number;
  netCashMovement: number;
  positiveCashMonths: number;
  totalMonths: number;
  averageMonthlyInflow: number;
  averageMonthlyOutflow: number;
  monthlyCashFlow: MonthlyCashPointDto[];
  topInflowCounterparties: CounterpartySummaryDto[];
  topOutflowCounterparties: CounterpartySummaryDto[];
  methodologyNote: string;
}

export interface TransactionApiDto {
  id: string;
  transactionDate: string;
  description: string;
  amount: number;
  direction: 'IN' | 'OUT';
  category: string;
  counterparty: string | null;
  isSynthetic: boolean;
}

export interface WorkingCapitalApiResponse {
  asOfDate: string;
  currency: string;
  isSyntheticDemo: boolean;
  receivablesOutstanding: number;
  pendingInvoiceCount: number;
  overdueReceivables: number;
  overdueInvoiceCount: number;
  inventoryValue: number;
  inventoryAvailable: boolean;
  payablesValue: number;
  payablesAvailable: boolean;
  operatingWorkingCapitalProxy: number;
  dsoDays: number | null;
  dscr: number | null;
  agingBuckets: { bucket: string; count: number; amount: number }[];
  pendingInvoices: {
    invoiceNumber: string;
    customerName: string;
    invoiceDate: string;
    dueDate: string | null;
    amount: number;
    paidAmount: number;
    balanceDue: number;
    status: string;
    daysOverdue: number;
  }[];
  inventoryItems: {
    sku: string;
    productName: string;
    quantity: number;
    unitCost: number;
    totalValue: number;
    snapshotDate: string;
  }[];
  limitations: string[];
}

export interface MetricSnapshot {
  mae: number | null;
  rmse: number | null;
  mapePercent: number | null;
  sampleCount: number;
}

export interface UciModelComparisonRow {
  modelKey: string;
  modelName: string;
  isBaseline: boolean;
  isSelected: boolean;
  validationMetrics: MetricSnapshot;
  testMetrics: MetricSnapshot;
  walkForwardMetrics: MetricSnapshot;
  beatsBaselineOnVal: boolean;
  beatsBaselineOnTest: boolean;
  beatsBaselineOnWalkForward: boolean;
}

export interface UciDatasetSummary {
  datasetName: string;
  sourceUrl: string;
  currency: string;
  rawRows: number;
  cleanRows: number;
  completeMonths: number;
  supervisedRows: number;
  completeMonthRange: string;
  trainMonths: string[];
  validationMonths: string[];
  testMonths: string[];
  excludedPartialMonths: string[];
  isProductionReady: boolean;
  selectionCriterion: string;
}

export interface ModelEvaluationSummary {
  modelName: string;
  modelVersion: string;
  baselineName: string;
  trainedAt: string;
  trainingPeriod: string;
  validationPeriod: string;
  trainSamples: number;
  testSamples: number;
  modelMae: number;
  modelRmse: number;
  modelMapePercent: number | null;
  baselineMae: number;
  baselineRmse: number;
  baselineMapePercent: number | null;
  beatsBaseline: boolean;
  isSyntheticData: boolean;
  evaluationCurrency?: string | null;
  uciWalkForwardRmse?: number | null;
  uciTestRmse?: number | null;
  uciTestMapePercent?: number | null;
  isProductionReady?: boolean;
  featureWeights: Record<string, number>;
}

export interface RevenueForecastApiResponse {
  currency: string;
  isSyntheticDemo: boolean;
  method: string;
  modelName: string;
  modelVersion: string;
  mlModelUsed: boolean;
  dataSufficiencyStatus: string;
  sufficientHistory: boolean;
  historyMonths: number;
  inputPeriod: string;
  trainingPeriod: string | null;
  validationPeriod: string | null;
  forecastPeriod: string | null;
  trainedAt: string | null;
  predictionTimestamp: string | null;
  evaluation: ModelEvaluationSummary | null;
  datasetSummary?: UciDatasetSummary | null;
  modelComparison?: UciModelComparisonRow[];
  historicalSeries: {
    monthKey: string;
    monthLabel: string;
    revenue: number;
    expenses?: number;
    predictedBacktestRevenue?: number | null;
  }[];
  forecastSeries: {
    monthKey: string;
    monthLabel: string;
    predictedRevenue: number;
    baselineRevenue?: number | null;
    expectedExpensesEstimate?: number | null;
    expectedNetCashMovement?: number | null;
    isForecast: boolean;
  }[];
  formulaBasis: {
    formula: string;
    latestMonthLabel: string;
    latestRevenue: number;
    previousMonthLabel: string;
    previousRevenue: number;
    twoMonthsAgoLabel: string;
    twoMonthsAgoRevenue: number;
  } | null;
  limitations: string[];
}

export interface CsvImportApiResponse {
  importId: string;
  importType: 'TRANSACTIONS' | 'INVOICES' | 'INVENTORY';
  fileName: string;
  status: string;
  totalRows: number;
  validRows: number;
  errorRows: number;
  netValueImpact: number;
  errors: ValidationDetail[];
  createdAt: string;
}
