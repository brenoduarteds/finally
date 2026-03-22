'use client';

interface ConnectionStatusProps {
  status: 'connected' | 'reconnecting' | 'disconnected';
}

const statusColors: Record<string, string> = {
  connected: 'bg-profit',
  reconnecting: 'bg-accent-yellow',
  disconnected: 'bg-loss',
};

const statusLabels: Record<string, string> = {
  connected: 'Connected',
  reconnecting: 'Reconnecting...',
  disconnected: 'Disconnected',
};

export default function ConnectionStatus({ status }: ConnectionStatusProps) {
  return (
    <div className="flex items-center gap-2 text-xs text-text-secondary">
      <span className={`inline-block h-2 w-2 rounded-full ${statusColors[status]}`} />
      {statusLabels[status]}
    </div>
  );
}
