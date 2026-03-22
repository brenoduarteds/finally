'use client';

import { useState, useEffect, useCallback } from 'react';
import type { Portfolio, PortfolioSnapshot } from '@/types/api';

export function usePortfolio() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [history, setHistory] = useState<PortfolioSnapshot[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPortfolio = useCallback(async () => {
    try {
      const res = await fetch('/api/portfolio');
      if (!res.ok) throw new Error('Failed to fetch portfolio');
      const data: Portfolio = await res.json();
      setPortfolio(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  }, []);

  const fetchHistory = useCallback(async () => {
    try {
      const res = await fetch('/api/portfolio/history');
      if (!res.ok) throw new Error('Failed to fetch history');
      const data = await res.json();
      // API returns {snapshots: [...]}
      setHistory(data.snapshots ?? data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  }, []);

  const executeTrade = useCallback(async (ticker: string, quantity: number, side: 'buy' | 'sell') => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/portfolio/trade', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticker, quantity, side }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({ detail: 'Trade failed' }));
        throw new Error(errData.detail ?? 'Trade failed');
      }
      // Re-fetch portfolio after trade
      await fetchPortfolio();
      await fetchHistory();
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Unknown error';
      setError(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [fetchPortfolio, fetchHistory]);

  const refresh = useCallback(async () => {
    await Promise.all([fetchPortfolio(), fetchHistory()]);
  }, [fetchPortfolio, fetchHistory]);

  useEffect(() => {
    fetchPortfolio();
    fetchHistory();
  }, [fetchPortfolio, fetchHistory]);

  return { portfolio, history, executeTrade, loading, error, refresh };
}
