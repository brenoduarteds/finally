'use client';

import ConnectionStatus from './ConnectionStatus';

interface HeaderProps {
  totalValue: number;
  cashBalance: number;
  connectionStatus: 'connected' | 'reconnecting' | 'disconnected';
}

function formatCurrency(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
  }).format(value);
}

export default function Header({ totalValue, cashBalance, connectionStatus }: HeaderProps) {
  return (
    <header className="flex items-center justify-between border-b border-panel-border bg-panel px-6 py-3">
      <h1 className="text-xl font-bold text-accent-yellow">FinAlly</h1>
      <div className="flex items-center gap-6">
        <div className="text-sm">
          <span className="text-text-secondary">Portfolio: </span>
          <span className="font-semibold text-text-primary">{formatCurrency(totalValue)}</span>
        </div>
        <div className="text-sm">
          <span className="text-text-secondary">Cash: </span>
          <span className="font-semibold text-text-primary">{formatCurrency(cashBalance)}</span>
        </div>
        <ConnectionStatus status={connectionStatus} />
      </div>
    </header>
  );
}
