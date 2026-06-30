from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from risk_management.risk_rules import RiskLimits
from risk_management.risk_rules import RiskRuleEngine


@dataclass(frozen=True, slots=True)
class ProtectionStatus:
    can_trade: bool
    reasons: list[str]
    day_start_balance: float
    peak_equity: float


class PortfolioProtection:
    """Tracks account protection state and blocks trading on risk breaches."""

    def __init__(self, starting_balance: float, limits: RiskLimits | None = None) -> None:
        if starting_balance <= 0:
            raise ValueError("Starting balance must be positive")

        self.rules = RiskRuleEngine(limits)
        self.rules.validate_strategy_mode()
        self.current_day: date | None = None
        self.day_start_balance = starting_balance
        self.peak_equity = starting_balance

    def roll_day(self, trading_day: date, current_balance: float) -> None:
        if self.current_day != trading_day:
            self.current_day = trading_day
            self.day_start_balance = current_balance

    def update_peak(self, current_balance: float) -> None:
        self.peak_equity = max(self.peak_equity, current_balance)

    def evaluate(self, current_balance: float, open_trades: int) -> ProtectionStatus:
        self.update_peak(current_balance)

        reasons: list[str] = []
        if self.rules.is_daily_loss_breached(self.day_start_balance, current_balance):
            reasons.append("Maximum daily loss exceeded")
        if self.rules.is_drawdown_breached(self.peak_equity, current_balance):
            reasons.append("Maximum drawdown exceeded")
        if self.rules.is_open_trade_limit_breached(open_trades):
            reasons.append("Maximum open trades reached")

        return ProtectionStatus(
            can_trade=len(reasons) == 0,
            reasons=reasons,
            day_start_balance=self.day_start_balance,
            peak_equity=self.peak_equity,
        )
