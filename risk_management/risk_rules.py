from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RiskLimits:
    risk_percent_per_trade: float = 0.01
    max_daily_loss_percent: float = 0.025
    max_drawdown_percent: float = 0.10
    max_open_trades: int = 3
    allow_martingale: bool = False
    allow_grid: bool = False
    allow_loss_recovery: bool = False


class RiskRuleEngine:
    """Evaluates risk constraints for strategy and portfolio state."""

    def __init__(self, limits: RiskLimits | None = None) -> None:
        self.limits = limits or RiskLimits()

    def validate_strategy_mode(self) -> None:
        if self.limits.allow_martingale:
            raise ValueError("Martingale is not permitted")
        if self.limits.allow_grid:
            raise ValueError("Grid trading is not permitted")
        if self.limits.allow_loss_recovery:
            raise ValueError("Loss recovery is not permitted")

    def is_daily_loss_breached(self, day_start_balance: float, current_balance: float) -> bool:
        if day_start_balance <= 0:
            raise ValueError("Day start balance must be positive")
        loss_pct = max(0.0, (day_start_balance - current_balance) / day_start_balance)
        return loss_pct >= self.limits.max_daily_loss_percent

    def is_drawdown_breached(self, peak_equity: float, current_balance: float) -> bool:
        if peak_equity <= 0:
            raise ValueError("Peak equity must be positive")
        drawdown = max(0.0, (peak_equity - current_balance) / peak_equity)
        return drawdown >= self.limits.max_drawdown_percent

    def is_open_trade_limit_breached(self, open_trades: int) -> bool:
        if open_trades < 0:
            raise ValueError("Open trades cannot be negative")
        return open_trades >= self.limits.max_open_trades
