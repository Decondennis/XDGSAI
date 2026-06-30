from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from strategies.signal import Direction


@dataclass(frozen=True, slots=True)
class TradeRecord:
    """Represents one fully simulated trade."""

    entry_time: datetime
    exit_time: datetime
    direction: Direction
    entry_price: float
    exit_price: float
    stop_loss: float
    take_profit: float
    quantity: float
    gross_pnl: float
    net_pnl: float
    commission_paid: float
    r_multiple: float
    reason: str


class Portfolio:
    """Tracks trade results and account equity over a backtest run."""

    def __init__(self, starting_balance: float) -> None:
        self.starting_balance = starting_balance
        self.balance = starting_balance
        self.trades: list[TradeRecord] = []
        self.equity_curve: list[float] = [starting_balance]

    def add_trade(self, trade: TradeRecord) -> None:
        self.trades.append(trade)
        self.balance += trade.net_pnl
        self.equity_curve.append(self.balance)
