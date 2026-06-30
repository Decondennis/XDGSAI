from __future__ import annotations

from datetime import datetime

import pandas as pd

from strategies.base_strategy import BaseStrategy
from strategies.signal import Direction
from strategies.signal import TradeSignal


class GoldStrategy(BaseStrategy):
    """Pure rule-based XAUUSD strategy using trend, stochastic, and ATR risk rules."""

    required_columns = {
        "timestamp",
        "close",
        "ema_50",
        "ema_200",
        "stochastic_k",
        "stochastic_d",
        "atr_14",
    }

    def __init__(self, atr_multiplier: float = 1.5, risk_reward_ratio: float = 2.0) -> None:
        self.atr_multiplier = atr_multiplier
        self.risk_reward_ratio = risk_reward_ratio

    def generate_signal(self, candles: pd.DataFrame) -> TradeSignal | None:
        self._validate_columns(candles)
        if len(candles) < 2:
            return None

        frame = candles.sort_values("timestamp").reset_index(drop=True)
        previous = frame.iloc[-2]
        current = frame.iloc[-1]
        return self._row_to_signal(previous, current)

    def generate_signals(self, candles: pd.DataFrame) -> list[TradeSignal]:
        self._validate_columns(candles)
        if len(candles) < 2:
            return []

        frame = candles.sort_values("timestamp").reset_index(drop=True)
        signals: list[TradeSignal] = []
        for index in range(1, len(frame)):
            signal = self._row_to_signal(frame.iloc[index - 1], frame.iloc[index])
            if signal is not None:
                signals.append(signal)
        return signals

    def _validate_columns(self, candles: pd.DataFrame) -> None:
        missing = self.required_columns.difference(candles.columns)
        if missing:
            missing_list = ", ".join(sorted(missing))
            raise ValueError(f"Missing required columns for strategy: {missing_list}")

    def _row_to_signal(self, previous: pd.Series, current: pd.Series) -> TradeSignal | None:
        if any(pd.isna(current[col]) for col in self.required_columns if col != "timestamp"):
            return None
        if any(pd.isna(previous[col]) for col in ["stochastic_k", "stochastic_d"]):
            return None

        timestamp = self._to_datetime(current["timestamp"])
        entry = float(current["close"])
        atr_value = float(current["atr_14"])
        risk_distance = atr_value * self.atr_multiplier

        buy_trend = entry > float(current["ema_200"]) and float(current["ema_50"]) > float(current["ema_200"])
        sell_trend = entry < float(current["ema_200"]) and float(current["ema_50"]) < float(current["ema_200"])

        previous_k = float(previous["stochastic_k"])
        previous_d = float(previous["stochastic_d"])
        current_k = float(current["stochastic_k"])
        current_d = float(current["stochastic_d"])

        upward_cross = previous_k <= previous_d and current_k > current_d
        downward_cross = previous_k >= previous_d and current_k < current_d

        if buy_trend and upward_cross and previous_k < 20:
            stop_loss = entry - risk_distance
            take_profit = entry + (risk_distance * self.risk_reward_ratio)
            reason = (
                "BUY: close above EMA200, EMA50 above EMA200, stochastic upward cross, "
                "previous stochastic below 20"
            )
            return TradeSignal(timestamp, Direction.BUY, entry, stop_loss, take_profit, reason)

        if sell_trend and downward_cross and previous_k > 80:
            stop_loss = entry + risk_distance
            take_profit = entry - (risk_distance * self.risk_reward_ratio)
            reason = (
                "SELL: close below EMA200, EMA50 below EMA200, stochastic downward cross, "
                "previous stochastic above 80"
            )
            return TradeSignal(timestamp, Direction.SELL, entry, stop_loss, take_profit, reason)

        return None

    @staticmethod
    def _to_datetime(value: object) -> datetime:
        parsed = pd.to_datetime(value, utc=True)
        return parsed.to_pydatetime()
