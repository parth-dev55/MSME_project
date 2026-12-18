import { Line, LineChart, ResponsiveContainer } from 'recharts';

interface SparklineChartProps {
  values: number[];
  color: string;
}

export function SparklineChart({ values, color }: SparklineChartProps) {
  const data = values.map((v, idx) => ({ idx, v }));

  return (
    <div className="h-6 w-16 shrink-0">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <Line
            type="monotone"
            dataKey="v"
            stroke={color}
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
