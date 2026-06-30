from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_adx(
    frame: pd.DataFrame,
    high_column: str = "high",
    low_column: str = "low",
    close_column: str = "close",
    length: int = 14,
) -> pd.DataFrame:
    """Add ADX and directional movement columns to a price frame."""

    result = frame.copy()
    adx_frame = ta.adx(
        result[high_column],
        result[low_column],
        result[close_column],
        length=length,
    )
    result["adx"] = adx_frame[f"ADX_{length}"]
    result["dmp"] = adx_frame[f"DMP_{length}"]
    result["dmn"] = adx_frame[f"DMN_{length}"]
    return result
