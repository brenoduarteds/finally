'use client';

import { useState } from 'react';

interface TradeBarProps {
  onTrade: (ticker: string, quantity: number, side: 'buy' | 'sell') => Promise<void>;
  loading: boolean;
}

export default function TradeBar({ onTrade, loading }: TradeBarProps) {
  const [ticker, setTicker] = useState('');
  const [quantity, setQuantity] = useState('');
  const [message, setMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  const handleTrade = async (side: 'buy' | 'sell') => {
    const trimmedTicker = ticker.trim().toUpperCase();
    const qty = parseInt(quantity, 10);

    if (!trimmedTicker) {
      setMessage({ text: 'Enter a ticker', type: 'error' });
      return;
    }
    if (!qty || qty <= 0) {
      setMessage({ text: 'Enter valid quantity', type: 'error' });
      return;
    }

    try {
      await onTrade(trimmedTicker, qty, side);
      setMessage({ text: `${side.toUpperCase()} ${qty} ${trimmedTicker} executed`, type: 'success' });
      setTicker('');
      setQuantity('');
    } catch (err) {
      setMessage({ text: err instanceof Error ? err.message : 'Trade failed', type: 'error' });
    }

    setTimeout(() => setMessage(null), 3000);
  };

  return (
    <div className="border-t border-panel-border bg-panel px-3 py-3">
      <h3 className="mb-2 text-sm font-semibold text-text-secondary uppercase tracking-wider">
        Trade
      </h3>
      <div className="flex items-center gap-2">
        <input
          type="text"
          value={ticker}
          onChange={(e) => setTicker(e.target.value)}
          placeholder="TICKER"
          className="w-20 bg-terminal text-text-primary text-sm px-2 py-1.5 rounded border border-panel-border outline-none focus:border-accent-blue"
        />
        <input
          type="number"
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          placeholder="Qty"
          min={1}
          className="w-16 bg-terminal text-text-primary text-sm px-2 py-1.5 rounded border border-panel-border outline-none focus:border-accent-blue"
        />
        <button
          onClick={() => handleTrade('buy')}
          disabled={loading}
          className="rounded bg-profit/80 px-3 py-1.5 text-sm font-semibold text-white hover:bg-profit disabled:opacity-50"
        >
          Buy
        </button>
        <button
          onClick={() => handleTrade('sell')}
          disabled={loading}
          className="rounded bg-loss/80 px-3 py-1.5 text-sm font-semibold text-white hover:bg-loss disabled:opacity-50"
        >
          Sell
        </button>
      </div>
      {message && (
        <p className={`mt-1 text-xs ${message.type === 'success' ? 'text-profit' : 'text-loss'}`}>
          {message.text}
        </p>
      )}
    </div>
  );
}
