'use client';

import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface MainChartProps {
  ticker: string;
  priceHistory: number[];
}

export default function MainChart({ ticker, priceHistory }: MainChartProps) {
  const chartData = priceHistory.map((price, i) => ({ index: i, price }));

  return (
    <div className="flex flex-col rounded border border-panel-border bg-panel p-4">
      <h3 className="mb-2 text-sm font-semibold text-text-secondary uppercase tracking-wider">
        {ticker || 'Select a ticker'}
      </h3>
      {chartData.length > 1 ? (
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#209dd7" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#209dd7" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#30363d" />
            <XAxis dataKey="index" hide />
            <YAxis
              domain={['auto', 'auto']}
              tick={{ fill: '#8b949e', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#161b22',
                border: '1px solid #30363d',
                borderRadius: 4,
                color: '#e6edf3',
                fontSize: 12,
              }}
              labelFormatter={() => ''}
              formatter={(value: number) => [`$${value.toFixed(2)}`, 'Price']}
            />
            <Area
              type="monotone"
              dataKey="price"
              stroke="#209dd7"
              strokeWidth={2}
              fill="url(#priceGradient)"
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      ) : (
        <div className="flex h-[250px] items-center justify-center text-sm text-text-secondary">
          {ticker ? 'Waiting for price data...' : 'Click a ticker to view chart'}
        </div>
      )}
    </div>
  );
}
