from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PositionSizingConfig:
    risk_percent_per_trade: float = 0.01
    contract_size: float = 100.0
    min_lot_size: float = 0.01
    max_lot_size: float = 100.0
    lot_step: float = 0.01


@dataclass(frozen=True, slots=True)
class PositionSizeResult:
    risk_amount: float
    stop_distance: float
    position_size_units: float
    lot_size: float


class PositionSizingCalculator:
    """Calculates fixed-risk lot size and position sizing metrics."""

    def __init__(self, config: PositionSizingConfig | None = None) -> None:
        self.config = config or PositionSizingConfig()

    def calculate(self, account_balance: float, entry_price: float, stop_loss: float) -> PositionSizeResult:
        if account_balance <= 0:
            raise ValueError("Account balance must be positive")

        stop_distance = abs(entry_price - stop_loss)
        if stop_distance <= 0:
            raise ValueError("Stop distance must be greater than zero")

        risk_amount = account_balance * self.config.risk_percent_per_trade
        position_size_units = risk_amount / stop_distance
        raw_lot_size = position_size_units / self.config.contract_size
        lot_size = self._normalize_lot_size(raw_lot_size)

        return PositionSizeResult(
            risk_amount=risk_amount,
            stop_distance=stop_distance,
            position_size_units=lot_size * self.config.contract_size,
            lot_size=lot_size,
        )

    def _normalize_lot_size(self, lot_size: float) -> float:
        stepped = round(lot_size / self.config.lot_step) * self.config.lot_step
        capped = max(self.config.min_lot_size, min(self.config.max_lot_size, stepped))
        return round(capped, 6)
