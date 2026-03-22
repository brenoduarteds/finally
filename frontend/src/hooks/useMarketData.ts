'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import type { PriceUpdate } from '@/types/api';

type ConnectionStatus = 'connected' | 'reconnecting' | 'disconnected';

const MAX_HISTORY_POINTS = 50;

export function useMarketData() {
  const [prices, setPrices] = useState<Record<string, PriceUpdate>>({});
  const [priceHistory, setPriceHistory] = useState<Record<string, number[]>>({});
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>('disconnected');
  const eventSourceRef = useRef<EventSource | null>(null);

  const connect = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    const es = new EventSource('/api/stream/prices');
    eventSourceRef.current = es;

    es.onopen = () => {
      setConnectionStatus('connected');
    };

    es.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        // SSE sends all tickers as a dict: {AAPL: {...}, GOOGL: {...}, ...}
        const updates: Record<string, PriceUpdate> =
          data.ticker ? { [data.ticker]: data } : data;

        setPrices((prev) => ({ ...prev, ...updates }));
        setPriceHistory((prev) => {
          const next = { ...prev };
          for (const [ticker, update] of Object.entries(updates)) {
            const existing = next[ticker] ?? [];
            next[ticker] = [...existing, (update as PriceUpdate).price].slice(-MAX_HISTORY_POINTS);
          }
          return next;
        });
      } catch {
        // ignore malformed events
      }
    };

    es.onerror = () => {
      setConnectionStatus('reconnecting');
      // EventSource auto-retries on error
    };
  }, []);

  useEffect(() => {
    connect();
    return () => {
      eventSourceRef.current?.close();
    };
  }, [connect]);

  return { prices, priceHistory, connectionStatus };
}
