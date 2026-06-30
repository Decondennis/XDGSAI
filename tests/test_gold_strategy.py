from __future__ import annotations

from pathlib import Path

import pandas as pd

from strategies.gold_strategy import GoldStrategy
from strategies.signal import Direction


def load_historical_xauusd_frame() -> pd.DataFrame:
    csv_path = Path("tests/data/xauusd_h1_strategy_sample.csv")
    frame = pd.read_csv(csv_path)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    return frame


def test_generate_signals_returns_buy_and_sell_from_historical_data() -> None:
    frame = load_historical_xauusd_frame()
    strategy = GoldStrategy()

    signals = strategy.generate_signals(frame)

    assert len(signals) == 2
    assert signals[0].direction == Direction.BUY
    assert signals[1].direction == Direction.SELL


def test_buy_signal_has_expected_risk_values() -> None:
    frame = load_historical_xauusd_frame().iloc[:2]
    strategy = GoldStrategy()

    signal = strategy.generate_signal(frame)

    assert signal is not None
    assert signal.direction == Direction.BUY
    assert signal.entry == 2055.0
    assert signal.stop_loss == 2043.0
    assert signal.take_profit == 2079.0
    assert "stochastic upward cross" in signal.reason


def test_sell_signal_has_expected_risk_values() -> None:
    frame = load_historical_xauusd_frame().iloc[4:7]
    strategy = GoldStrategy()

    signal = strategy.generate_signal(frame)

    assert signal is not None
    assert signal.direction == Direction.SELL
    assert signal.entry == 1990.0
    assert signal.stop_loss == 2005.0
    assert signal.take_profit == 1960.0
    assert "stochastic downward cross" in signal.reason


def test_no_signal_when_trend_and_entry_conditions_do_not_align() -> None:
    frame = load_historical_xauusd_frame().iloc[2:4]
    strategy = GoldStrategy()

    signal = strategy.generate_signal(frame)

    assert signal is None
