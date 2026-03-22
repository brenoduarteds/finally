'use client';

import { useState, useEffect, useCallback } from 'react';

export function useWatchlist() {
  const [watchlist, setWatchlist] = useState<string[]>([]);

  const fetchWatchlist = useCallback(async () => {
    try {
      const res = await fetch('/api/watchlist');
      if (!res.ok) throw new Error('Failed to fetch watchlist');
      const data = await res.json();
      // API returns {watchlist: [{ticker, price, ...}]}
      const items = data.watchlist ?? data;
      const tickers = Array.isArray(items)
        ? items.map((item: string | { ticker: string }) =>
            typeof item === 'string' ? item : item.ticker
          )
        : [];
      setWatchlist(tickers);
    } catch {
      // silently fail
    }
  }, []);

  const addTicker = useCallback(async (ticker: string) => {
    try {
      const res = await fetch('/api/watchlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticker: ticker.toUpperCase() }),
      });
      if (!res.ok) throw new Error('Failed to add ticker');
      await fetchWatchlist();
    } catch {
      // silently fail
    }
  }, [fetchWatchlist]);

  const removeTicker = useCallback(async (ticker: string) => {
    try {
      const res = await fetch(`/api/watchlist/${ticker}`, {
        method: 'DELETE',
      });
      if (!res.ok) throw new Error('Failed to remove ticker');
      await fetchWatchlist();
    } catch {
      // silently fail
    }
  }, [fetchWatchlist]);

  const refresh = useCallback(async () => {
    await fetchWatchlist();
  }, [fetchWatchlist]);

  useEffect(() => {
    fetchWatchlist();
  }, [fetchWatchlist]);

  return { watchlist, addTicker, removeTicker, refresh };
}
