from __future__ import annotations

import math

import numpy as np

from backtesting.portfolio import TradeRecord


def win_rate(trades: list[TradeRecord]) -> float:
    if not trades:
        return 0.0
    winners = sum(1 for trade in trades if trade.net_pnl > 0)
    return winners / len(trades)


def profit_factor(trades: list[TradeRecord]) -> float:
    gross_profit = sum(trade.net_pnl for trade in trades if trade.net_pnl > 0)
    gross_loss = abs(sum(trade.net_pnl for trade in trades if trade.net_pnl < 0))
    if gross_loss == 0:
        return math.inf if gross_profit > 0 else 0.0
    return gross_profit / gross_loss


def max_drawdown(equity_curve: list[float]) -> float:
    if len(equity_curve) < 2:
        return 0.0
    peak = equity_curve[0]
    max_dd = 0.0
    for equity in equity_curve:
        peak = max(peak, equity)
        drawdown = (peak - equity) / peak if peak > 0 else 0.0
        max_dd = max(max_dd, drawdown)
    return max_dd


def sharpe_ratio(trades: list[TradeRecord], risk_free_rate: float = 0.0) -> float:
    if len(trades) < 2:
        return 0.0
    returns = np.array([trade.r_multiple for trade in trades], dtype=float)
    excess_returns = returns - risk_free_rate
    std = float(np.std(excess_returns, ddof=1))
    if std == 0:
        return 0.0
    mean = float(np.mean(excess_returns))
    return (mean / std) * math.sqrt(len(excess_returns))


def average_r_multiple(trades: list[TradeRecord]) -> float:
    if not trades:
        return 0.0
    return float(np.mean([trade.r_multiple for trade in trades]))
