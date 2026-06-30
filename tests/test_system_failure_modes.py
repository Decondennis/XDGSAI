from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import settings
from mt5_connector.orders import MT5OrderError


def test_failure_auth_blocks_access_when_required(test_client: TestClient) -> None:
    previous_required = settings.api_auth_required
    previous_key = settings.api_key
    settings.api_auth_required = True
    settings.api_key = "audit-secret"

    try:
        unauthorized = test_client.get("/api/v1/trades")
        assert unauthorized.status_code == 401

        authorized = test_client.get("/api/v1/trades", headers={"X-API-Key": "audit-secret"})
        assert authorized.status_code == 200
    finally:
        settings.api_auth_required = previous_required
        settings.api_key = previous_key


def test_failure_execute_now_mt5_error_returns_503_and_trade_persists(test_client: TestClient, monkeypatch) -> None:
    from app.api import backend

    class FakeConnection:
        def connect(self) -> None:
            return None

        def disconnect(self) -> None:
            return None

    monkeypatch.setattr(backend, "MT5Connection", FakeConnection)
    monkeypatch.setattr(backend, "send_buy", lambda *args, **kwargs: (_ for _ in ()).throw(MT5OrderError("simulated reject")))

    response = test_client.post(
        "/api/v1/signal",
        json={
            "symbol": "XAUUSD",
            "direction": "BUY",
            "entry_price": "3320.00000000",
            "stop_loss": "3310.00000000",
            "take_profit": "3340.00000000",
            "lot_size": "0.1000",
            "strategy_name": "gold_strategy_failure",
            "execute_now": True,
        },
    )

    assert response.status_code == 503
    assert "Signal stored as trade" in response.json()["detail"]

    trades_response = test_client.get("/api/v1/trades")
    assert trades_response.status_code == 200
    assert len(trades_response.json()) == 1


def test_failure_signal_validation_rejects_invalid_levels(test_client: TestClient) -> None:
    response = test_client.post(
        "/api/v1/signal",
        json={
            "symbol": "XAUUSD",
            "direction": "BUY",
            "entry_price": "3320.00000000",
            "stop_loss": "3330.00000000",
            "take_profit": "3340.00000000",
            "lot_size": "0.1000",
            "strategy_name": "gold_strategy_failure",
            "execute_now": False,
        },
    )

    assert response.status_code == 422
    payload = response.json()
    assert payload["error"] == "validation_error"


def test_failure_train_model_rejects_small_dataset(test_client: TestClient) -> None:
    rows = [
        {
            "ema_relationship": 0.2,
            "rsi_14": 50.0,
            "macd": 0.1,
            "stochastic_k": 55.0,
            "stochastic_d": 51.0,
            "atr_14": 8.0,
            "adx": 23.0,
            "market_structure_code": 1.0,
            "doji": 0.0,
            "bullish_engulfing": 1.0,
            "bearish_engulfing": 0.0,
            "session_asian": 0.0,
            "session_london": 1.0,
            "session_newyork": 0.0,
            "spread": 18.0,
            "volatility_10": 28.0,
            "label": 1,
        }
        for _ in range(10)
    ]

    response = test_client.post(
        "/api/v1/train-model",
        json={
            "model_name": "too_small",
            "test_size": 0.2,
            "rows": rows,
        },
    )

    assert response.status_code == 422
    payload = response.json()
    assert payload["error"] == "validation_error"
