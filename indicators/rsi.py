from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_rsi(frame: pd.DataFrame, close_column: str = "close", length: int = 14) -> pd.DataFrame:
    """Add a 14-period RSI column to a price frame."""

    result = frame.copy()
    result[f"rsi_{length}"] = ta.rsi(result[close_column], length=length)
    return result
