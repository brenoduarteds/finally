'use client';

import { useState, useCallback } from 'react';
import type { ChatMessage, ChatResponse } from '@/types/api';

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = useCallback(async (text: string) => {
    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      content: text,
      actions: null,
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      });

      if (!res.ok) throw new Error('Chat request failed');

      const data: ChatResponse = await res.json();

      const assistantMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: data.message,
        actions: {
          trades: data.trades.map((t) => ({
            id: crypto.randomUUID(),
            ticker: t.ticker,
            side: t.side as 'buy' | 'sell',
            quantity: t.quantity,
            price: 0,
            executed_at: new Date().toISOString(),
          })),
          watchlist_changes: data.watchlist_changes.map((w) => ({
            ticker: w.ticker,
            action: w.action as 'add' | 'remove',
          })),
        },
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch {
      const errorMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: 'Sorry, something went wrong. Please try again.',
        actions: null,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  }, []);

  return { messages, sendMessage, loading };
}
