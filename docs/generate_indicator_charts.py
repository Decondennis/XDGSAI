from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from indicators import add_adx
from indicators import add_atr
from indicators import add_ema_indicators
from indicators import add_macd
from indicators import add_rsi
from indicators import add_stochastic
from indicators import detect_market_structure

matplotlib.use("Agg")


def build_sample_frame() -> pd.DataFrame:
    timestamps = pd.date_range("2026-01-01", periods=240, freq="h", tz="UTC")
    close = pd.Series([3300 + index * 0.4 + ((index % 12) - 6) * 1.2 for index in range(len(timestamps))])
    open_price = close.shift(1).fillna(close.iloc[0] - 1.0)
    high = pd.concat([open_price, close], axis=1).max(axis=1) + 2.5
    low = pd.concat([open_price, close], axis=1).min(axis=1) - 2.5
    volume = pd.Series([1200 + (index % 24) * 15 for index in range(len(timestamps))])
    return pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": open_price,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
        }
    )


def write_charts(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    frame = build_sample_frame()
    trend_frame = add_ema_indicators(frame)
    momentum_frame = add_rsi(add_macd(add_stochastic(add_atr(add_adx(frame)))))
    structure_frame = detect_market_structure(frame)

    fig, axis = plt.subplots(figsize=(12, 6))
    axis.plot(trend_frame["timestamp"], trend_frame["close"], label="Close")
    axis.plot(trend_frame["timestamp"], trend_frame["ema_50"], label="EMA 50")
    axis.plot(trend_frame["timestamp"], trend_frame["ema_200"], label="EMA 200")
    axis.set_title("GSAI Trend Indicators")
    axis.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "trend_indicators.png")
    plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
    axes[0].plot(momentum_frame["timestamp"], momentum_frame["rsi_14"], label="RSI 14")
    axes[0].axhline(70, linestyle="--", linewidth=0.8)
    axes[0].axhline(30, linestyle="--", linewidth=0.8)
    axes[0].legend()
    axes[0].set_title("Momentum Indicators")
    axes[1].plot(momentum_frame["timestamp"], momentum_frame["stochastic_k"], label="Stochastic %K")
    axes[1].plot(momentum_frame["timestamp"], momentum_frame["stochastic_d"], label="Stochastic %D")
    axes[1].legend()
    axes[2].plot(momentum_frame["timestamp"], momentum_frame["macd"], label="MACD")
    axes[2].plot(momentum_frame["timestamp"], momentum_frame["macd_signal"], label="Signal")
    axes[2].bar(momentum_frame["timestamp"], momentum_frame["macd_histogram"], label="Histogram")
    axes[2].legend()
    fig.tight_layout()
    fig.savefig(output_dir / "momentum_indicators.png")
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    axes[0].plot(structure_frame["timestamp"], structure_frame["close"], label="Close")
    for label in ["HH", "HL", "LH", "LL"]:
        subset = structure_frame[structure_frame["market_structure"] == label]
        axes[0].scatter(subset["timestamp"], subset["close"], label=label)
    axes[0].legend()
    axes[0].set_title("Market Structure")
    axes[1].plot(momentum_frame["timestamp"], momentum_frame["atr_14"], label="ATR 14")
    axes[1].plot(momentum_frame["timestamp"], momentum_frame["adx"], label="ADX 14")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(output_dir / "market_structure.png")
    plt.close(fig)


if __name__ == "__main__":
    write_charts(Path("docs/charts"))
