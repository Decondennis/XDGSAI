from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from backtesting.engine import BacktestConfig
from backtesting.engine import BacktestEngine
from strategies.base_strategy import BaseStrategy
from strategies.signal import Direction
from strategies.signal import TradeSignal


@dataclass
class StaticSignalStrategy(BaseStrategy):
    signals: list[TradeSignal]

    def generate_signal(self, candles: pd.DataFrame) -> TradeSignal | None:
        return self.signals[-1] if self.signals else None

    def generate_signals(self, candles: pd.DataFrame) -> list[TradeSignal]:
        return self.signals


def sample_candles() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2026-06-01T00:00:00Z",
                    "2026-06-01T01:00:00Z",
                    "2026-06-01T02:00:00Z",
                    "2026-06-01T03:00:00Z",
                    "2026-06-01T04:00:00Z",
                    "2026-06-01T05:00:00Z",
                ],
                utc=True,
            ),
            "open": [2050, 2052, 2058, 2042, 2039, 2040],
            "high": [2053, 2066, 2053, 2054, 2042, 2044],
            "low": [2048, 2050, 2040, 2038, 2030, 2036],
            "close": [2052, 2058, 2044, 2051, 2039, 2043],
            "timeframe": ["H1", "H1", "H1", "H1", "H1", "H1"],
        }
    )


def test_backtest_generates_required_report_metrics() -> None:
    candles = sample_candles()
    signals = [
        TradeSignal(
            timestamp=pd.Timestamp("2026-06-01T00:00:00Z").to_pydatetime(),
            direction=Direction.BUY,
            entry=2052.0,
            stop_loss=2042.0,
            take_profit=2064.0,
            reason="test buy",
        ),
        TradeSignal(
            timestamp=pd.Timestamp("2026-06-01T02:00:00Z").to_pydatetime(),
            direction=Direction.SELL,
            entry=2044.0,
            stop_loss=2052.0,
            take_profit=2032.0,
            reason="test sell",
        ),
    ]

    strategy = StaticSignalStrategy(signals)
    engine = BacktestEngine(
        strategy,
        BacktestConfig(
            starting_balance=10_000,
            spread=0.2,
            slippage=0.05,
            commission_per_lot_per_side=2.0,
            trade_size_lots=1.0,
            timeframe="H1",
        ),
    )

    report = engine.run(candles)

    assert report.total_trades == 2
    assert report.winning_trades == 1
    assert report.losing_trades == 1
    assert 0 <= report.win_rate <= 1
    assert report.profit_factor > 0
    assert report.maximum_drawdown >= 0
    assert isinstance(report.sharpe_ratio, float)
    assert isinstance(report.average_r_multiple, float)
    assert len(report.equity_curve) == 3


def test_backtest_applies_costs_to_net_pnl() -> None:
    candles = sample_candles()
    signal = TradeSignal(
        timestamp=pd.Timestamp("2026-06-01T00:00:00Z").to_pydatetime(),
        direction=Direction.BUY,
        entry=2052.0,
        stop_loss=2042.0,
        take_profit=2064.0,
        reason="cost test",
    )
    engine = BacktestEngine(
        StaticSignalStrategy([signal]),
        BacktestConfig(
            starting_balance=10_000,
            spread=0.2,
            slippage=0.05,
            commission_per_lot_per_side=2.0,
            trade_size_lots=1.0,
            timeframe="H1",
        ),
    )

    report = engine.run(candles)

    assert report.total_trades == 1
    trade = report.trades[0]
    assert trade.commission_paid == 4.0
    assert trade.gross_pnl > trade.net_pnl
    assert trade.net_pnl == trade.gross_pnl - trade.commission_paid


def test_backtest_handles_no_trades() -> None:
    candles = sample_candles()
    report = BacktestEngine(StaticSignalStrategy([])).run(candles)

    assert report.total_trades == 0
    assert report.win_rate == 0.0
    assert report.average_r_multiple == 0.0
    assert report.equity_curve == [10_000.0]
