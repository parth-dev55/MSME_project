import { RevenueExpensesChart } from '@/components/charts/RevenueExpensesChart';
import { ChartHorizon, MonthlyCashPoint } from '@/types/dashboard';

interface RevenueExpensesCardProps {
  horizon: ChartHorizon;
  onChangeHorizon: (horizon: ChartHorizon) => void;
  series: MonthlyCashPoint[];
}

const HORIZON_OPTIONS: { id: ChartHorizon; label: string }[] = [
  { id: '6m', label: '6 Months' },
  { id: '12m', label: '12 Months' },
  { id: 'fy', label: 'This Financial Year' },
];

export function RevenueExpensesCard({
  horizon,
  onChangeHorizon,
  series,
}: RevenueExpensesCardProps) {
  return (
    <section className="flex h-full flex-col justify-between rounded-xl border border-slate-200/90 bg-white p-6 shadow-sm">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">
            Revenue vs Expenses
          </h2>
          <p className="text-xs text-slate-500">
            Monthly revenue, operating expenses, and net cash movement
          </p>
        </div>

        <div className="inline-flex self-start rounded-lg border border-slate-200 bg-slate-50 p-1">
          {HORIZON_OPTIONS.map((opt) => {
            const active = horizon === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                onClick={() => onChangeHorizon(opt.id)}
                className={[
                  'rounded-md px-3 py-1.5 text-xs font-medium transition',
                  active
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900',
                ].join(' ')}
              >
                {opt.label}
              </button>
            );
          })}
        </div>
      </div>

      <RevenueExpensesChart data={series} />
    </section>
  );
}
