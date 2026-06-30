import type { EquityPoint, Trade } from "../types";

export function toNumber(value: string | null): number {
  if (value === null) {
    return 0;
  }

  const parsed = Number(value);
  if (Number.isNaN(parsed)) {
    return 0;
  }
  return parsed;
}

export function normalizeAiConfidence(value: string | null): number {
  const numeric = toNumber(value);
  if (numeric <= 1) {
    return numeric * 100;
  }
  return numeric;
}

export function getOpenTrades(trades: Trade[]): Trade[] {
  return trades.filter((trade) => trade.exit_price === null);
}

export function getAverageOpenAiConfidence(trades: Trade[]): number {
  const openTrades = getOpenTrades(trades);
  if (openTrades.length === 0) {
    return 0;
  }

  const total = openTrades.reduce((sum, trade) => sum + normalizeAiConfidence(trade.ai_confidence), 0);
  return total / openTrades.length;
}

export function buildEquityCurve(trades: Trade[], currentBalance: number): EquityPoint[] {
  const closed = trades
    .filter((trade) => trade.profit_loss !== null)
    .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());

  const realizedTotal = closed.reduce((sum, trade) => sum + toNumber(trade.profit_loss), 0);
  const startingBalance = currentBalance - realizedTotal;

  const points: EquityPoint[] = [{ label: "Start", equity: round2(startingBalance) }];
  let equity = startingBalance;

  closed.forEach((trade, index) => {
    equity += toNumber(trade.profit_loss);
    points.push({
      label: `T${index + 1}`,
      equity: round2(equity)
    });
  });

  return points;
}

export function getMaxDrawdownPercent(curve: EquityPoint[]): number {
  if (curve.length === 0) {
    return 0;
  }

  let peak = curve[0].equity;
  let maxDrawdown = 0;
  curve.forEach((point) => {
    if (point.equity > peak) {
      peak = point.equity;
      return;
    }

    if (peak <= 0) {
      return;
    }

    const drawdown = ((peak - point.equity) / peak) * 100;
    if (drawdown > maxDrawdown) {
      maxDrawdown = drawdown;
    }
  });

  return maxDrawdown;
}

export function formatMoney(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2
  }).format(value);
}

export function formatPercent(value: number): string {
  return `${value.toFixed(2)}%`;
}

function round2(value: number): number {
  return Math.round(value * 100) / 100;
}
