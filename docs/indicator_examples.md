# Indicator Examples

The technical indicator engine in `indicators/` is designed to be reused by trading strategies, backtesting flows, and AI feature pipelines.

## Generated Example Charts

- `docs/charts/trend_indicators.png`: close price with EMA 50 and EMA 200.
- `docs/charts/momentum_indicators.png`: RSI 14, stochastic 14/3/3, and MACD.
- `docs/charts/market_structure.png`: market structure labels with ATR 14 and ADX 14.

Regenerate the charts with:

```bash
python docs/generate_indicator_charts.py
```

## Example Usage

```python
import pandas as pd

from indicators import add_ema_indicators
from indicators import add_rsi
from indicators import detect_market_structure

frame = pd.read_csv("candles.csv")
frame = add_ema_indicators(frame)
frame = add_rsi(frame)
frame = detect_market_structure(frame)
```
