from __future__ import annotations

import pandas as pd
import pandas_ta as ta


def add_stochastic(
    frame: pd.DataFrame,
    high_column: str = "high",
    low_column: str = "low",
    close_column: str = "close",
    k_period: int = 14,
    d_period: int = 3,
    slowing: int = 3,
) -> pd.DataFrame:
    """Add stochastic %K and %D columns using 14/3/3 settings."""

    result = frame.copy()
    stochastic_frame = ta.stoch(
        result[high_column],
        result[low_column],
        result[close_column],
        k=k_period,
        d=d_period,
        smooth_k=slowing,
    )
    result["stochastic_k"] = stochastic_frame[f"STOCHk_{k_period}_{d_period}_{slowing}"]
    result["stochastic_d"] = stochastic_frame[f"STOCHd_{k_period}_{d_period}_{slowing}"]
    return result
