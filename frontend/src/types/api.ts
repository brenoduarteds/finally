export interface PriceUpdate {
  ticker: string;
  price: number;
  previous_price: number;
  timestamp: string;
  change: number;
  change_percent: number;
  direction: 'up' | 'down' | 'flat';
}

export interface Position {
  ticker: string;
  quantity: number;
  avg_cost: number;
  current_price: number;
  unrealized_pnl: number;
  pnl_percent: number;
  weight: number;
}

export interface Portfolio {
  cash_balance: number;
  total_value: number;
  positions: Position[];
  unrealized_pnl: number;
}

export interface Trade {
  id: string;
  ticker: string;
  side: 'buy' | 'sell';
  quantity: number;
  price: number;
  executed_at: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  actions?: {
    trades?: Trade[];
    watchlist_changes?: { ticker: string; action: 'add' | 'remove' }[];
  } | null;
  created_at: string;
}

export interface ChatResponse {
  message: string;
  trades: { ticker: string; side: string; quantity: number }[];
  watchlist_changes: { ticker: string; action: string }[];
}

export interface PortfolioSnapshot {
  total_value: number;
  recorded_at: string;
}
