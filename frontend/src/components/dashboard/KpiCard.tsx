import {
  ArrowUp,
  ArrowUpRight,
  Banknote,
  Clock,
  Receipt,
  TrendingUp,
  Wallet,
} from 'lucide-react';
import { SparklineChart } from '@/components/charts/SparklineChart';
import { KpiMetricItem, KpiTone } from '@/types/dashboard';
import { formatInr } from '@/utils/formatters';

const TONE_STYLES: Record<
  KpiTone,
  { badgeBg: string; sparkColor: string; subtextColor: string }
> = {
  blue: {
    badgeBg: 'bg-blue-50 text-blue-600',
    sparkColor: '#1d4ed8',
    subtextColor: 'text-emerald-700',
  },
  amber: {
    badgeBg: 'bg-amber-50 text-amber-700',
    sparkColor: '#b45309',
    subtextColor: 'text-amber-700',
  },
  green: {
    badgeBg: 'bg-emerald-50 text-emerald-700',
    sparkColor: '#15803d',
    subtextColor: 'text-emerald-700',
  },
  red: {
    badgeBg: 'bg-rose-50 text-rose-600',
    sparkColor: '#b91c1c',
    subtextColor: 'text-rose-600',
  },
};

function renderKpiIcon(id: string) {
  switch (id) {
    case 'revenue':
      return <TrendingUp className="h-4 w-4" />;
    case 'expenses':
      return <Receipt className="h-4 w-4" />;
    case 'cashflow':
      return <Banknote className="h-4 w-4" />;
    case 'receivables':
      return <Clock className="h-4 w-4" />;
    default:
      return <Wallet className="h-4 w-4" />;
  }
}

export function KpiCard({ item }: { item: KpiMetricItem }) {
  const style = TONE_STYLES[item.tone];

  return (
    <div className="flex flex-col justify-between rounded-xl border border-slate-200/90 bg-white p-5 shadow-sm transition hover:border-slate-300">
      <div className="flex items-start justify-between gap-2">
        <span className="text-[13px] font-medium leading-snug text-slate-500">
          {item.label}
        </span>
        <div
          className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${style.badgeBg}`}
        >
          {renderKpiIcon(item.id)}
        </div>
      </div>

      <div className="mt-3 text-2xl font-bold tracking-tight text-slate-900">
        {formatInr(item.value)}
      </div>

      <div className="mt-3 flex items-end justify-between gap-2">
        <div
          className={`flex items-start gap-1 text-xs font-medium leading-tight ${style.subtextColor}`}
        >
          {item.subtextType === 'up-positive' && (
            <ArrowUpRight className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          )}
          {item.subtextType === 'up-warning' && (
            <ArrowUp className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          )}
          <span>{item.subtext}</span>
        </div>

        <SparklineChart values={item.sparkline} color={style.sparkColor} />
      </div>
    </div>
  );
}
