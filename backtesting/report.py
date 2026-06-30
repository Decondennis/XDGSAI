from __future__ import annotations

from dataclasses import dataclass

from backtesting.portfolio import TradeRecord


@dataclass(frozen=True, slots=True)
class BacktestReport:
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    maximum_drawdown: float
    sharpe_ratio: float
    average_r_multiple: float
    equity_curve: list[float]
    trades: list[TradeRecord]

    def to_dict(self) -> dict:
        return {
            "total_trades": self.total_trades,
            "winning_trades": self.winning_trades,
            "losing_trades": self.losing_trades,
            "win_rate": self.win_rate,
            "profit_factor": self.profit_factor,
            "maximum_drawdown": self.maximum_drawdown,
            "sharpe_ratio": self.sharpe_ratio,
            "average_r_multiple": self.average_r_multiple,
            "equity_curve": self.equity_curve,
            "trades": [trade.__dict__ for trade in self.trades],
        }
