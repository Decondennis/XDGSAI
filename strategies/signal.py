from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Direction(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True, slots=True)
class TradeSignal:
    """Standard signal payload produced by all strategy modules."""

    timestamp: datetime
    direction: Direction
    entry: float
    stop_loss: float
    take_profit: float
    reason: str
