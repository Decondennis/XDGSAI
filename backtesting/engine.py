from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from backtesting.metrics import average_r_multiple
from backtesting.metrics import max_drawdown
from backtesting.metrics import profit_factor
from backtesting.metrics import sharpe_ratio
from backtesting.metrics import win_rate
from backtesting.portfolio import Portfolio
from backtesting.portfolio import TradeRecord
from backtesting.report import BacktestReport
from strategies.base_strategy import BaseStrategy
from strategies.signal import Direction
from strategies.signal import TradeSignal


@dataclass(frozen=True, slots=True)
class BacktestConfig:
    starting_balance: float = 10_000.0
    spread: float = 0.2
    slippage: float = 0.05
    commission_per_lot_per_side: float = 3.0
    trade_size_lots: float = 1.0
    timeframe: str | None = None


class BacktestEngine:
    """Simulates strategy signals over historical candles with trading costs."""

    def __init__(self, strategy: BaseStrategy, config: BacktestConfig | None = None) -> None:
        self.strategy = strategy
        self.config = config or BacktestConfig()

    def run(self, candles: pd.DataFrame) -> BacktestReport:
        frame = self._prepare_candles(candles)
        signals = self.strategy.generate_signals(frame)

        portfolio = Portfolio(starting_balance=self.config.starting_balance)
        for signal in signals:
            trade = self._simulate_trade(signal, frame)
            if trade is not None:
                portfolio.add_trade(trade)

        trades = portfolio.trades
        winning = sum(1 for trade in trades if trade.net_pnl > 0)
        losing = sum(1 for trade in trades if trade.net_pnl < 0)

        return BacktestReport(
            total_trades=len(trades),
            winning_trades=winning,
            losing_trades=losing,
            win_rate=win_rate(trades),
            profit_factor=profit_factor(trades),
            maximum_drawdown=max_drawdown(portfolio.equity_curve),
            sharpe_ratio=sharpe_ratio(trades),
            average_r_multiple=average_r_multiple(trades),
            equity_curve=portfolio.equity_curve,
            trades=trades,
        )

    def _prepare_candles(self, candles: pd.DataFrame) -> pd.DataFrame:
        frame = candles.copy()
        if self.config.timeframe is not None and "timeframe" in frame.columns:
            frame = frame[frame["timeframe"] == self.config.timeframe]
        frame = frame.sort_values("timestamp").reset_index(drop=True)
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
        return frame

    def _simulate_trade(self, signal: TradeSignal, candles: pd.DataFrame) -> TradeRecord | None:
        index = self._find_signal_index(signal.timestamp, candles)
        if index is None or index + 1 >= len(candles):
            return None

        future = candles.iloc[index + 1 :]
        entry_price = self._apply_entry_cost(signal.entry, signal.direction)
        stop_loss = float(signal.stop_loss)
        take_profit = float(signal.take_profit)
        risk_per_unit = self._risk_per_unit(entry_price, stop_loss, signal.direction)
        if risk_per_unit <= 0:
            return None

        for _, candle in future.iterrows():
            outcome = self._evaluate_bar(
                direction=signal.direction,
                low=float(candle["low"]),
                high=float(candle["high"]),
                stop_loss=stop_loss,
                take_profit=take_profit,
            )
            if outcome is None:
                continue

            raw_exit = take_profit if outcome == "tp" else stop_loss
            exit_price = self._apply_exit_cost(raw_exit, signal.direction)
            quantity = self.config.trade_size_lots
            gross_pnl = self._gross_pnl(entry_price, exit_price, signal.direction, quantity)
            commission_paid = 2 * self.config.commission_per_lot_per_side * quantity
            net_pnl = gross_pnl - commission_paid
            r_multiple = net_pnl / (risk_per_unit * quantity)

            return TradeRecord(
                entry_time=signal.timestamp,
                exit_time=self._to_datetime(candle["timestamp"]),
                direction=signal.direction,
                entry_price=entry_price,
                exit_price=exit_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                quantity=quantity,
                gross_pnl=gross_pnl,
                net_pnl=net_pnl,
                commission_paid=commission_paid,
                r_multiple=r_multiple,
                reason=signal.reason,
            )
        return None

    @staticmethod
    def _to_datetime(value: object) -> datetime:
        parsed = pd.to_datetime(value, utc=True)
        return parsed.to_pydatetime()

    def _find_signal_index(self, timestamp: datetime, candles: pd.DataFrame) -> int | None:
        ts = pd.to_datetime(timestamp, utc=True)
        matches = candles.index[candles["timestamp"] == ts].tolist()
        if not matches:
            return None
        return int(matches[0])

    def _apply_entry_cost(self, entry: float, direction: Direction) -> float:
        half_spread = self.config.spread / 2
        if direction == Direction.BUY:
            return entry + half_spread + self.config.slippage
        return entry - half_spread - self.config.slippage

    def _apply_exit_cost(self, exit_price: float, direction: Direction) -> float:
        half_spread = self.config.spread / 2
        if direction == Direction.BUY:
            return exit_price - half_spread - self.config.slippage
        return exit_price + half_spread + self.config.slippage

    @staticmethod
    def _risk_per_unit(entry_price: float, stop_loss: float, direction: Direction) -> float:
        if direction == Direction.BUY:
            return entry_price - stop_loss
        return stop_loss - entry_price

    @staticmethod
    def _gross_pnl(entry_price: float, exit_price: float, direction: Direction, quantity: float) -> float:
        if direction == Direction.BUY:
            return (exit_price - entry_price) * quantity
        return (entry_price - exit_price) * quantity

    @staticmethod
    def _evaluate_bar(direction: Direction, low: float, high: float, stop_loss: float, take_profit: float) -> str | None:
        if direction == Direction.BUY:
            hit_stop = low <= stop_loss
            hit_target = high >= take_profit
        else:
            hit_stop = high >= stop_loss
            hit_target = low <= take_profit

        # Conservative fill ordering: when both are touched in one bar, treat it as stop first.
        if hit_stop:
            return "sl"
        if hit_target:
            return "tp"
        return None
