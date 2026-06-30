from __future__ import annotations

import pandas as pd


def detect_market_structure(
    frame: pd.DataFrame,
    high_column: str = "high",
    low_column: str = "low",
) -> pd.DataFrame:
    """Label higher highs, higher lows, lower highs, and lower lows candle to candle."""

    result = frame.copy()
    previous_high = result[high_column].shift(1)
    previous_low = result[low_column].shift(1)

    result["higher_high"] = result[high_column] > previous_high
    result["higher_low"] = result[low_column] > previous_low
    result["lower_high"] = result[high_column] < previous_high
    result["lower_low"] = result[low_column] < previous_low

    labels = pd.Series(index=result.index, dtype="object")
    labels = labels.mask(result["higher_high"], "HH")
    labels = labels.mask(result["higher_low"] & labels.isna(), "HL")
    labels = labels.mask(result["lower_high"] & labels.isna(), "LH")
    labels = labels.mask(result["lower_low"] & labels.isna(), "LL")
    result["market_structure"] = labels
    return result
