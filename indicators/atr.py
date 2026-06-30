from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_atr(
    frame: pd.DataFrame,
    high_column: str = "high",
    low_column: str = "low",
    close_column: str = "close",
    length: int = 14,
) -> pd.DataFrame:
    """Add a 14-period average true range column to a price frame."""

    result = frame.copy()
    result[f"atr_{length}"] = ta.atr(
        result[high_column],
        result[low_column],
        result[close_column],
        length=length,
    )
    return result
