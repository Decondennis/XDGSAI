from __future__ import annotations

import pandas as pd

from indicators import add_adx
from indicators import add_atr
from indicators import add_ema_indicators
from indicators import add_macd
from indicators import add_rsi
from indicators import add_stochastic
from indicators import detect_market_structure


def build_frame() -> pd.DataFrame:
    timestamps = pd.date_range("2026-01-01", periods=260, freq="h", tz="UTC")
    close = pd.Series([3300 + index * 0.35 + ((index % 10) - 5) * 0.9 for index in range(len(timestamps))])
    open_price = close.shift(1).fillna(close.iloc[0] - 1.0)
    high = pd.concat([open_price, close], axis=1).max(axis=1) + 2.0
    low = pd.concat([open_price, close], axis=1).min(axis=1) - 2.0
    return pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": open_price,
            "high": high,
            "low": low,
            "close": close,
        }
    )


def test_add_ema_indicators_creates_expected_columns() -> None:
    frame = add_ema_indicators(build_frame())

    assert "ema_50" in frame.columns
    assert "ema_200" in frame.columns
    assert frame["ema_200"].notna().sum() > 0


def test_add_rsi_and_macd_create_expected_columns() -> None:
    frame = add_macd(add_rsi(build_frame()))

    assert "rsi_14" in frame.columns
    assert "macd" in frame.columns
    assert "macd_signal" in frame.columns
    assert "macd_histogram" in frame.columns


def test_add_stochastic_atr_and_adx_create_expected_columns() -> None:
    frame = add_adx(add_atr(add_stochastic(build_frame())))

    assert "stochastic_k" in frame.columns
    assert "stochastic_d" in frame.columns
    assert "atr_14" in frame.columns
    assert "adx" in frame.columns
    assert "dmp" in frame.columns
    assert "dmn" in frame.columns


def test_market_structure_detects_expected_labels() -> None:
    frame = pd.DataFrame(
        {
            "high": [10, 12, 11, 13],
            "low": [5, 6, 4, 5],
            "close": [7, 11, 8, 12],
        }
    )

    result = detect_market_structure(frame)

    assert result.loc[1, "market_structure"] == "HH"
    assert result.loc[2, "market_structure"] == "LH"
    assert result.loc[2, "lower_low"]
    assert result.loc[3, "market_structure"] == "HH"
