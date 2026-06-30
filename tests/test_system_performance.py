from __future__ import annotations

import time
from datetime import datetime
from datetime import timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from ai_engine.features import build_feature_frame


UTC = ZoneInfo("UTC")


def test_performance_endpoint_latency_with_seeded_trades(test_client: TestClient) -> None:
    for index in range(60):
        created_at = datetime(2026, 6, 1, tzinfo=UTC) + timedelta(hours=index)
        response = test_client.post(
            "/api/v1/trades",
            json={
                "symbol": "XAUUSD",
                "direction": "BUY" if index % 2 == 0 else "SELL",
                "entry_price": "3300.00000000",
                "exit_price": "3310.00000000",
                "stop_loss": "3290.00000000",
                "take_profit": "3330.00000000",
                "lot_size": "0.3000",
                "profit_loss": "75.00000000" if index % 2 == 0 else "-45.00000000",
                "risk_reward": "1.4000",
                "strategy_name": "perf_seed",
                "ai_confidence": "70.0000",
                "created_at": created_at.isoformat(),
            },
        )
        assert response.status_code == 201

    start = time.perf_counter()
    performance_response = test_client.get("/api/v1/performance")
    elapsed = time.perf_counter() - start

    assert performance_response.status_code == 200
    assert elapsed < 2.0


def test_feature_engineering_latency_baseline() -> None:
    rows = 2500
    timestamps = pd.date_range("2026-01-01", periods=rows, freq="h", tz="UTC")
    base = np.linspace(3300, 3450, rows)
    close = base + np.sin(np.arange(rows) / 8) * 3
    open_price = np.roll(close, 1)
    open_price[0] = close[0] - 1

    frame = pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": open_price,
            "high": np.maximum(open_price, close) + 2,
            "low": np.minimum(open_price, close) - 2,
            "close": close,
            "ema_50": pd.Series(close).ewm(span=50, adjust=False).mean(),
            "ema_200": pd.Series(close).ewm(span=200, adjust=False).mean(),
            "rsi_14": np.clip(50 + np.sin(np.arange(rows) / 6) * 20, 5, 95),
            "macd": np.sin(np.arange(rows) / 9),
            "stochastic_k": np.clip(50 + np.sin(np.arange(rows) / 5) * 35, 1, 99),
            "stochastic_d": np.clip(50 + np.cos(np.arange(rows) / 5) * 35, 1, 99),
            "atr_14": np.full(rows, 8.0),
            "adx": np.clip(20 + np.sin(np.arange(rows) / 7) * 12, 5, 60),
            "market_structure": np.where(np.sin(np.arange(rows) / 4) > 0, "HH", "LL"),
            "spread": np.full(rows, 18.0),
        }
    )

    start = time.perf_counter()
    feature_frame = build_feature_frame(frame)
    elapsed = time.perf_counter() - start

    assert len(feature_frame) == rows
    assert elapsed < 2.5
