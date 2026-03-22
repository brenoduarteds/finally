'use client';

import { Treemap, ResponsiveContainer } from 'recharts';
import type { Position } from '@/types/api';

interface PortfolioHeatmapProps {
  positions: Position[];
}

interface TreemapNode {
  name: string;
  size: number;
  pnlPercent: number;
}

function getColor(pnlPercent: number): string {
  if (pnlPercent > 5) return '#2ea043';
  if (pnlPercent > 0) return '#3fb950';
  if (pnlPercent === 0) return '#30363d';
  if (pnlPercent > -5) return '#f85149';
  return '#da3633';
}

interface CustomContentProps {
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  name?: string;
  pnlPercent?: number;
}

function CustomContent({ x = 0, y = 0, width = 0, height = 0, name, pnlPercent = 0 }: CustomContentProps) {
  if (width < 20 || height < 20) return null;
  return (
    <g>
      <rect x={x} y={y} width={width} height={height} fill={getColor(pnlPercent)} stroke="#0d1117" strokeWidth={2} />
      {width > 40 && height > 30 && (
        <>
          <text x={x + width / 2} y={y + height / 2 - 6} textAnchor="middle" fill="#e6edf3" fontSize={12} fontWeight="bold">
            {name}
          </text>
          <text x={x + width / 2} y={y + height / 2 + 10} textAnchor="middle" fill="#e6edf3" fontSize={10}>
            {pnlPercent >= 0 ? '+' : ''}{pnlPercent.toFixed(1)}%
          </text>
        </>
      )}
    </g>
  );
}

export default function PortfolioHeatmap({ positions }: PortfolioHeatmapProps) {
  const data: TreemapNode[] = positions.map((p) => ({
    name: p.ticker,
    size: Math.max(p.weight, 0.01),
    pnlPercent: p.pnl_percent,
  }));

  return (
    <div className="flex flex-col rounded border border-panel-border bg-panel p-4">
      <h3 className="mb-2 text-sm font-semibold text-text-secondary uppercase tracking-wider">
        Portfolio Heatmap
      </h3>
      {data.length > 0 ? (
        <ResponsiveContainer width="100%" height={160}>
          <Treemap
            data={data}
            dataKey="size"
            stroke="#0d1117"
            content={<CustomContent />}
            isAnimationActive={false}
          />
        </ResponsiveContainer>
      ) : (
        <div className="flex h-[160px] items-center justify-center text-sm text-text-secondary">
          No positions to display
        </div>
      )}
    </div>
  );
}
