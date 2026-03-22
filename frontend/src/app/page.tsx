'use client';

import { useState } from 'react';
import { useMarketData } from '@/hooks/useMarketData';
import { usePortfolio } from '@/hooks/usePortfolio';
import { useWatchlist } from '@/hooks/useWatchlist';
import { useChat } from '@/hooks/useChat';
import Header from '@/components/Header';
import Watchlist from '@/components/Watchlist';
import TradeBar from '@/components/TradeBar';
import MainChart from '@/components/MainChart';
import PortfolioHeatmap from '@/components/PortfolioHeatmap';
import PnLChart from '@/components/PnLChart';
import PositionsTable from '@/components/PositionsTable';
import ChatPanel from '@/components/ChatPanel';

export default function Home() {
  const { prices, priceHistory, connectionStatus } = useMarketData();
  const { portfolio, history, executeTrade, loading: tradeLoading } = usePortfolio();
  const { watchlist, addTicker, removeTicker } = useWatchlist();
  const { messages, sendMessage, loading: chatLoading } = useChat();
  const [selectedTicker, setSelectedTicker] = useState('');

  return (
    <div className="flex h-screen flex-col">
      <Header
        totalValue={portfolio?.total_value ?? 0}
        cashBalance={portfolio?.cash_balance ?? 0}
        connectionStatus={connectionStatus}
      />

      <div className="flex flex-1 overflow-hidden">
        {/* Left panel: Watchlist + Trade */}
        <div className="flex w-[280px] shrink-0 flex-col">
          <div className="flex-1 overflow-hidden">
            <Watchlist
              tickers={watchlist}
              prices={prices}
              priceHistory={priceHistory}
              onSelectTicker={setSelectedTicker}
              onAddTicker={addTicker}
              onRemoveTicker={removeTicker}
            />
          </div>
          <TradeBar onTrade={executeTrade} loading={tradeLoading} />
        </div>

        {/* Center: Charts + Positions */}
        <div className="flex flex-1 flex-col gap-4 overflow-y-auto p-4">
          <MainChart
            ticker={selectedTicker}
            priceHistory={priceHistory[selectedTicker] ?? []}
          />

          <div className="grid grid-cols-2 gap-4">
            <PortfolioHeatmap positions={portfolio?.positions ?? []} />
            <PnLChart history={history} />
          </div>

          <PositionsTable positions={portfolio?.positions ?? []} />
        </div>

        {/* Right panel: Chat */}
        <div className="w-[350px] shrink-0">
          <ChatPanel
            messages={messages}
            onSend={sendMessage}
            loading={chatLoading}
          />
        </div>
      </div>
    </div>
  );
}
