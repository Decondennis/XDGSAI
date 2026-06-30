from __future__ import annotations

from abc import ABC
from abc import abstractmethod

import pandas as pd

from strategies.signal import TradeSignal


class BaseStrategy(ABC):
    """Contract for strategy implementations consumed by backtesting and execution."""

    @abstractmethod
    def generate_signal(self, candles: pd.DataFrame) -> TradeSignal | None:
        """Generate a signal from the latest row in a candle frame."""

    @abstractmethod
    def generate_signals(self, candles: pd.DataFrame) -> list[TradeSignal]:
        """Generate all qualifying signals over the candle frame."""
