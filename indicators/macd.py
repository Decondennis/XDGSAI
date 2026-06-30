from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_macd(
    frame: pd.DataFrame,
    close_column: str = "close",
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> pd.DataFrame:
    """Add MACD, signal, and histogram columns to a price frame."""

    result = frame.copy()
    macd_frame = ta.macd(
        result[close_column],
        fast=fast_period,
        slow=slow_period,
        signal=signal_period,
    )
    result["macd"] = macd_frame[f"MACD_{fast_period}_{slow_period}_{signal_period}"]
    result["macd_signal"] = macd_frame[f"MACDs_{fast_period}_{slow_period}_{signal_period}"]
    result["macd_histogram"] = macd_frame[f"MACDh_{fast_period}_{slow_period}_{signal_period}"]
    return result
