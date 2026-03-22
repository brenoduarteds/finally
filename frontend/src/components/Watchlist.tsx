'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { LineChart, Line } from 'recharts';
import type { PriceUpdate } from '@/types/api';

interface WatchlistProps {
  tickers: string[];
  prices: Record<string, PriceUpdate>;
  priceHistory: Record<string, number[]>;
  onSelectTicker: (ticker: string) => void;
  onAddTicker: (ticker: string) => void;
  onRemoveTicker: (ticker: string) => void;
}

function formatPrice(value: number): string {
  return value.toFixed(2);
}

function formatPercent(value: number): string {
  const sign = value >= 0 ? '+' : '';
  return `${sign}${value.toFixed(2)}%`;
}

function WatchlistRow({
  ticker,
  price,
  sparkData,
  onSelect,
  onRemove,
}: {
  ticker: string;
  price: PriceUpdate | undefined;
  sparkData: number[];
  onSelect: () => void;
  onRemove: () => void;
}) {
  const [flashClass, setFlashClass] = useState('price-flash-none');
  const prevPriceRef = useRef<number | undefined>(undefined);

  useEffect(() => {
    if (!price) return;
    const prev = prevPriceRef.current;
    prevPriceRef.current = price.price;
    if (prev === undefined) return;

    if (price.price > prev) {
      setFlashClass('price-flash-up');
    } else if (price.price < prev) {
      setFlashClass('price-flash-down');
    }

    const timer = setTimeout(() => setFlashClass('price-flash-none'), 500);
    return () => clearTimeout(timer);
  }, [price]);

  const chartData = sparkData.map((v) => ({ v }));
  const changePercent = price?.change_percent ?? 0;
  const isPositive = changePercent >= 0;

  return (
    <div
      className={`flex cursor-pointer items-center justify-between px-3 py-2 hover:bg-panel-border/30 ${flashClass}`}
      onClick={onSelect}
    >
      <div className="flex flex-col">
        <span className="text-sm font-semibold text-text-primary">{ticker}</span>
        <span className="text-xs text-text-secondary">
          {price ? formatPrice(price.price) : '--'}
        </span>
      </div>
      <div className="flex items-center gap-2">
        {chartData.length > 1 && (
          <LineChart width={60} height={24} data={chartData}>
            <Line
              type="monotone"
              dataKey="v"
              stroke={isPositive ? '#3fb950' : '#f85149'}
              strokeWidth={1}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        )}
        <span className={`text-xs font-medium ${isPositive ? 'text-profit' : 'text-loss'}`}>
          {price ? formatPercent(changePercent) : '--'}
        </span>
        <button
          className="ml-1 text-text-secondary hover:text-loss"
          onClick={(e) => {
            e.stopPropagation();
            onRemove();
          }}
          aria-label={`Remove ${ticker}`}
        >
          &times;
        </button>
      </div>
    </div>
  );
}

export default function Watchlist({
  tickers,
  prices,
  priceHistory,
  onSelectTicker,
  onAddTicker,
  onRemoveTicker,
}: WatchlistProps) {
  const [showInput, setShowInput] = useState(false);
  const [newTicker, setNewTicker] = useState('');

  const handleAdd = useCallback(() => {
    const trimmed = newTicker.trim().toUpperCase();
    if (trimmed) {
      onAddTicker(trimmed);
      setNewTicker('');
      setShowInput(false);
    }
  }, [newTicker, onAddTicker]);

  return (
    <div className="flex flex-col border-r border-panel-border bg-panel">
      <div className="flex items-center justify-between border-b border-panel-border px-3 py-2">
        <h2 className="text-sm font-semibold text-text-secondary uppercase tracking-wider">
          Watchlist
        </h2>
        <button
          className="text-accent-blue hover:text-accent-yellow text-lg leading-none"
          onClick={() => setShowInput(!showInput)}
          aria-label="Add ticker"
        >
          +
        </button>
      </div>
      {showInput && (
        <div className="flex border-b border-panel-border px-3 py-2">
          <input
            type="text"
            value={newTicker}
            onChange={(e) => setNewTicker(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
            placeholder="TICKER"
            className="flex-1 bg-terminal text-text-primary text-sm px-2 py-1 rounded border border-panel-border outline-none focus:border-accent-blue"
            autoFocus
          />
          <button
            onClick={handleAdd}
            className="ml-2 text-sm text-accent-blue hover:text-accent-yellow"
          >
            Add
          </button>
        </div>
      )}
      <div className="flex-1 overflow-y-auto">
        {tickers.map((ticker) => (
          <WatchlistRow
            key={ticker}
            ticker={ticker}
            price={prices[ticker]}
            sparkData={priceHistory[ticker] ?? []}
            onSelect={() => onSelectTicker(ticker)}
            onRemove={() => onRemoveTicker(ticker)}
          />
        ))}
        {tickers.length === 0 && (
          <div className="px-3 py-4 text-center text-xs text-text-secondary">
            No tickers in watchlist
          </div>
        )}
      </div>
    </div>
  );
}
