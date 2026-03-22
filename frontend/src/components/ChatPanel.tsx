'use client';

import { useState, useRef, useEffect } from 'react';
import type { ChatMessage } from '@/types/api';

interface ChatPanelProps {
  messages: ChatMessage[];
  onSend: (text: string) => void;
  loading: boolean;
}

export default function ChatPanel({ messages, onSend, loading }: ChatPanelProps) {
  const [input, setInput] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || loading) return;
    onSend(trimmed);
    setInput('');
  };

  return (
    <div className="flex flex-col border-l border-panel-border bg-panel">
      <div className="border-b border-panel-border px-4 py-2">
        <h2 className="text-sm font-semibold text-text-secondary uppercase tracking-wider">
          AI Chat
        </h2>
      </div>

      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-3 space-y-3">
        {messages.length === 0 && (
          <p className="text-center text-xs text-text-secondary py-8">
            Ask me about your portfolio, request trades, or manage your watchlist.
          </p>
        )}
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[85%] rounded-lg px-3 py-2 text-sm ${
                msg.role === 'user'
                  ? 'bg-accent-blue/20 text-text-primary'
                  : 'bg-panel-border/50 text-text-primary'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.actions?.trades && msg.actions.trades.length > 0 && (
                <div className="mt-1.5 flex flex-wrap gap-1">
                  {msg.actions.trades.map((t) => (
                    <span
                      key={t.id}
                      className={`inline-block rounded px-1.5 py-0.5 text-[10px] font-medium ${
                        t.side === 'buy' ? 'bg-profit/20 text-profit' : 'bg-loss/20 text-loss'
                      }`}
                    >
                      {t.side.toUpperCase()} {t.quantity} {t.ticker}
                    </span>
                  ))}
                </div>
              )}
              {msg.actions?.watchlist_changes && msg.actions.watchlist_changes.length > 0 && (
                <div className="mt-1.5 flex flex-wrap gap-1">
                  {msg.actions.watchlist_changes.map((w) => (
                    <span
                      key={`${w.ticker}-${w.action}`}
                      className="inline-block rounded bg-accent-purple/20 px-1.5 py-0.5 text-[10px] font-medium text-accent-purple"
                    >
                      {w.action === 'add' ? '+' : '-'} {w.ticker}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="rounded-lg bg-panel-border/50 px-3 py-2 text-sm text-text-secondary">
              <span className="animate-pulse">Thinking...</span>
            </div>
          </div>
        )}
      </div>

      <div className="border-t border-panel-border px-4 py-3">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask anything..."
            className="flex-1 bg-terminal text-text-primary text-sm px-3 py-2 rounded border border-panel-border outline-none focus:border-accent-blue"
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="rounded bg-accent-blue px-4 py-2 text-sm font-semibold text-white hover:bg-accent-blue/80 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
