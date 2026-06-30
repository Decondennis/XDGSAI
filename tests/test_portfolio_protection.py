from __future__ import annotations

from datetime import date

from risk_management.portfolio_protection import PortfolioProtection
from risk_management.risk_rules import RiskLimits


def test_portfolio_protection_blocks_trade_on_daily_loss() -> None:
    protection = PortfolioProtection(10_000, RiskLimits())
    protection.roll_day(date(2026, 6, 27), current_balance=10_000)

    status = protection.evaluate(current_balance=9_740, open_trades=0)

    assert not status.can_trade
    assert "Maximum daily loss exceeded" in status.reasons


def test_portfolio_protection_blocks_trade_on_drawdown_and_open_trade_limit() -> None:
    protection = PortfolioProtection(10_000, RiskLimits())
    protection.roll_day(date(2026, 6, 27), current_balance=10_000)
    protection.update_peak(11_000)

    status = protection.evaluate(current_balance=9_800, open_trades=3)

    assert not status.can_trade
    assert "Maximum drawdown exceeded" in status.reasons
    assert "Maximum open trades reached" in status.reasons


def test_portfolio_protection_allows_trading_within_limits() -> None:
    protection = PortfolioProtection(10_000, RiskLimits())
    protection.roll_day(date(2026, 6, 27), current_balance=10_000)

    status = protection.evaluate(current_balance=9_900, open_trades=1)

    assert status.can_trade
    assert status.reasons == []
