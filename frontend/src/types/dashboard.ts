export type KpiTone = 'blue' | 'amber' | 'green' | 'red';

export type ChartHorizon = '6m' | '12m' | 'fy';

export interface KpiMetricItem {
  id: string;
  label: string;
  value: number;
  subtext: string;
  subtextType: 'up-positive' | 'up-warning' | 'text';
  tone: KpiTone;
  sparkline: number[];
}

export interface MonthlyCashPoint {
  month: string;
  revenue: number;
  expenses: number;
  netCashMovement: number;
}

export interface ReadinessFactor {
  name: string;
  label: string;
  weight: number;
  score: number | null;
  status: 'GOOD' | 'NEEDS_ATTENTION' | 'CRITICAL' | 'NOT_AVAILABLE';
  explanation: string;
}

export interface CreditReadinessSummary {
  score: number;
  maxScore: number;
  statusLabel: string;
  headline: string;
  summary: string;
  disclaimer: string;
  dataCompleteness: number;
  factors: ReadinessFactor[];
}

export interface EarlyWarningItem {
  id: string;
  severity: 'INFO' | 'WARNING' | 'CRITICAL';
  title: string;
  metric: string;
  observed: string;
  threshold: string;
  action: string;
}

export interface DemoBusinessProfile {
  id: string;
  name: string;
  ownerFirstName: string;
  ownerInitials: string;
  industry: string;
  fiscalYear: string;
  dateRangeLabel: string;
  lastUpdated: string;
  isSyntheticDemo: true;
  kpis: Record<ChartHorizon, KpiMetricItem[]>;
  monthlySeries: Record<ChartHorizon, MonthlyCashPoint[]>;
  readiness: CreditReadinessSummary;
  warnings: EarlyWarningItem[];
}
