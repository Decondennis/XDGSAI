from __future__ import annotations

import pytest

from risk_management.position_sizing import PositionSizingCalculator
from risk_management.position_sizing import PositionSizingConfig


def test_position_sizing_uses_default_one_percent_risk() -> None:
    calculator = PositionSizingCalculator(PositionSizingConfig())
    result = calculator.calculate(account_balance=10_000, entry_price=2050.0, stop_loss=2040.0)

    assert result.risk_amount == 100.0
    assert result.stop_distance == 10.0
    assert result.lot_size == 0.1
    assert result.position_size_units == 10.0


def test_position_sizing_enforces_min_max_and_step() -> None:
    calculator = PositionSizingCalculator(
        PositionSizingConfig(min_lot_size=0.05, max_lot_size=0.5, lot_step=0.01)
    )

    tiny = calculator.calculate(account_balance=1000, entry_price=2050.0, stop_loss=2049.9)
    huge = calculator.calculate(account_balance=1_000_000, entry_price=2050.0, stop_loss=2040.0)

    assert tiny.lot_size >= 0.05
    assert huge.lot_size <= 0.5


def test_position_sizing_rejects_invalid_inputs() -> None:
    calculator = PositionSizingCalculator()

    with pytest.raises(ValueError):
        calculator.calculate(account_balance=0, entry_price=2050.0, stop_loss=2040.0)
    with pytest.raises(ValueError):
        calculator.calculate(account_balance=10_000, entry_price=2050.0, stop_loss=2050.0)
