from __future__ import annotations

import pandas as pd


FEATURE_COLUMNS = [
    "ema_relationship",
    "rsi_14",
    "macd",
    "stochastic_k",
    "stochastic_d",
    "atr_14",
    "adx",
    "market_structure_code",
    "doji",
    "bullish_engulfing",
    "bearish_engulfing",
    "session_asian",
    "session_london",
    "session_newyork",
    "spread",
    "volatility_10",
]

MARKET_STRUCTURE_MAP = {"HH": 2, "HL": 1, "LH": -1, "LL": -2}


def _infer_session(hour: int) -> str:
    if 0 <= hour < 8:
        return "asian"
    if 8 <= hour < 16:
        return "london"
    return "newyork"


def build_feature_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Builds model-ready features for trade-quality scoring."""

    df = frame.copy().sort_values("timestamp").reset_index(drop=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    if "ema_50" not in df.columns or "ema_200" not in df.columns:
        raise ValueError("Input data must include ema_50 and ema_200 columns")

    df["ema_relationship"] = (df["ema_50"] - df["ema_200"]) / df["close"].replace(0, pd.NA)

    if "market_structure" in df.columns:
        df["market_structure_code"] = df["market_structure"].map(MARKET_STRUCTURE_MAP).fillna(0)
    else:
        df["market_structure_code"] = 0

    body = (df["close"] - df["open"]).abs()
    candle_range = (df["high"] - df["low"]).replace(0, pd.NA)
    df["doji"] = (body / candle_range <= 0.1).fillna(False).astype(int)

    prev_open = df["open"].shift(1)
    prev_close = df["close"].shift(1)
    df["bullish_engulfing"] = (
        (prev_close < prev_open)
        & (df["close"] > df["open"])
        & (df["close"] >= prev_open)
        & (df["open"] <= prev_close)
    ).fillna(False).astype(int)
    df["bearish_engulfing"] = (
        (prev_close > prev_open)
        & (df["close"] < df["open"])
        & (df["open"] >= prev_close)
        & (df["close"] <= prev_open)
    ).fillna(False).astype(int)

    session = df["timestamp"].dt.hour.apply(_infer_session)
    df["session_asian"] = (session == "asian").astype(int)
    df["session_london"] = (session == "london").astype(int)
    df["session_newyork"] = (session == "newyork").astype(int)

    if "spread" not in df.columns:
        df["spread"] = 0.0
    else:
        df["spread"] = df["spread"].fillna(0.0)

    returns = df["close"].pct_change()
    df["volatility_10"] = returns.rolling(10).std().fillna(0.0)

    for column in ["rsi_14", "macd", "stochastic_k", "stochastic_d", "atr_14", "adx"]:
        if column not in df.columns:
            raise ValueError(f"Input data must include {column} column")

    return df


def select_feature_matrix(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [column for column in FEATURE_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required features: {', '.join(missing)}")
    return frame[FEATURE_COLUMNS].copy()
