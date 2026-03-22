'use client';

import type { Position } from '@/types/api';

interface PositionsTableProps {
  positions: Position[];
}

function formatCurrency(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
  }).format(value);
}

function formatPercent(value: number): string {
  const sign = value >= 0 ? '+' : '';
  return `${sign}${value.toFixed(2)}%`;
}

export default function PositionsTable({ positions }: PositionsTableProps) {
  if (positions.length === 0) {
    return (
      <div className="rounded border border-panel-border bg-panel p-4">
        <h3 className="mb-2 text-sm font-semibold text-text-secondary uppercase tracking-wider">
          Positions
        </h3>
        <div className="py-4 text-center text-sm text-text-secondary">No positions yet</div>
      </div>
    );
  }

  return (
    <div className="rounded border border-panel-border bg-panel p-4 overflow-x-auto">
      <h3 className="mb-2 text-sm font-semibold text-text-secondary uppercase tracking-wider">
        Positions
      </h3>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-panel-border text-left text-xs text-text-secondary uppercase">
            <th className="py-2 pr-4">Ticker</th>
            <th className="py-2 pr-4 text-right">Qty</th>
            <th className="py-2 pr-4 text-right">Avg Cost</th>
            <th className="py-2 pr-4 text-right">Price</th>
            <th className="py-2 pr-4 text-right">P&L ($)</th>
            <th className="py-2 text-right">P&L (%)</th>
          </tr>
        </thead>
        <tbody>
          {positions.map((pos) => (
            <tr key={pos.ticker} className="border-b border-panel-border/50">
              <td className="py-2 pr-4 font-semibold text-text-primary">{pos.ticker}</td>
              <td className="py-2 pr-4 text-right text-text-primary">{pos.quantity}</td>
              <td className="py-2 pr-4 text-right text-text-secondary">{formatCurrency(pos.avg_cost)}</td>
              <td className="py-2 pr-4 text-right text-text-primary">{formatCurrency(pos.current_price)}</td>
              <td className={`py-2 pr-4 text-right font-medium ${pos.unrealized_pnl >= 0 ? 'text-profit' : 'text-loss'}`}>
                {formatCurrency(pos.unrealized_pnl)}
              </td>
              <td className={`py-2 text-right font-medium ${pos.pnl_percent >= 0 ? 'text-profit' : 'text-loss'}`}>
                {formatPercent(pos.pnl_percent)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
