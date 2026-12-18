import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { MonthlyCashPoint } from '@/types/dashboard';
import { formatCompactInr, formatInr } from '@/utils/formatters';

interface RevenueExpensesChartProps {
  data: MonthlyCashPoint[];
}

export function RevenueExpensesChart({ data }: RevenueExpensesChartProps) {
  return (
    <div className="mt-4">
      <div className="h-60 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart
            data={data}
            margin={{ top: 10, right: 12, left: 0, bottom: 4 }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke="#e2e8f0"
            />
            <XAxis
              dataKey="month"
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#64748b', fontSize: 12 }}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#64748b', fontSize: 12 }}
              tickFormatter={(value: number) => formatCompactInr(value)}
              width={56}
            />
            <Tooltip
              contentStyle={{
                borderRadius: '10px',
                border: '1px solid #e2e8f0',
                boxShadow: '0 4px 12px rgba(15, 23, 42, 0.08)',
                fontSize: '12px',
              }}
              formatter={(value) => formatInr(Number(value ?? 0))}
            />
            <Bar
              dataKey="revenue"
              name="Monthly Revenue"
              fill="#1d4ed8"
              radius={[4, 4, 0, 0]}
              barSize={18}
            />
            <Bar
              dataKey="expenses"
              name="Monthly Expenses"
              fill="#b45309"
              radius={[4, 4, 0, 0]}
              barSize={18}
            />
            <Line
              type="monotone"
              dataKey="netCashMovement"
              name="Net Cash Movement"
              stroke="#15803d"
              strokeWidth={2.5}
              dot={{ r: 3, fill: '#15803d' }}
              activeDot={{ r: 5 }}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      {/* Legend matching design */}
      <div className="mt-4 flex flex-wrap items-center gap-6 border-t border-slate-100 pt-3 text-xs font-medium text-slate-700">
        <span className="inline-flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-blue-700" />
          Monthly Revenue
        </span>
        <span className="inline-flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-amber-700" />
          Monthly Expenses
        </span>
        <span className="inline-flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-700" />
          Net Cash Movement
        </span>
      </div>
    </div>
  );
}
