from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_ema_indicators(
    frame: pd.DataFrame,
    close_column: str = "close",
    fast_period: int = 50,
    slow_period: int = 200,
) -> pd.DataFrame:
    """Add 50- and 200-period exponential moving averages to a price frame."""

    result = frame.copy()
    close = result[close_column]
    result[f"ema_{fast_period}"] = ta.ema(close, length=fast_period)
    result[f"ema_{slow_period}"] = ta.ema(close, length=slow_period)
    return result
