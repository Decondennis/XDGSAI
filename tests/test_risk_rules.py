from __future__ import annotations

import pytest

from risk_management.risk_rules import RiskLimits
from risk_management.risk_rules import RiskRuleEngine


def test_rule_engine_detects_daily_loss_drawdown_and_open_trade_limits() -> None:
    rules = RiskRuleEngine(RiskLimits())

    assert rules.is_daily_loss_breached(10_000, 9_740)
    assert rules.is_drawdown_breached(10_000, 8_990)
    assert rules.is_open_trade_limit_breached(3)


def test_rule_engine_enforces_no_martingale_grid_loss_recovery() -> None:
    with pytest.raises(ValueError, match="Martingale"):
        RiskRuleEngine(RiskLimits(allow_martingale=True)).validate_strategy_mode()
    with pytest.raises(ValueError, match="Grid"):
        RiskRuleEngine(RiskLimits(allow_grid=True)).validate_strategy_mode()
    with pytest.raises(ValueError, match="Loss recovery"):
        RiskRuleEngine(RiskLimits(allow_loss_recovery=True)).validate_strategy_mode()


def test_rule_engine_validates_input_ranges() -> None:
    rules = RiskRuleEngine(RiskLimits())

    with pytest.raises(ValueError):
        rules.is_daily_loss_breached(0, 100)
    with pytest.raises(ValueError):
        rules.is_drawdown_breached(0, 100)
    with pytest.raises(ValueError):
        rules.is_open_trade_limit_breached(-1)
