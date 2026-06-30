from __future__ import annotations

from dataclasses import dataclass

from fastapi.testclient import TestClient

from app.core.config import settings


def test_get_account_endpoint_with_mocked_mt5(test_client: TestClient, monkeypatch) -> None:
    from app.api import backend

    class FakeConnection:
        def connect(self) -> None:
            return None

        def disconnect(self) -> None:
            return None

    monkeypatch.setattr(backend, "MT5Connection", FakeConnection)
    monkeypatch.setattr(backend, "get_balance", lambda _connection: 12500.0)

    response = test_client.get("/api/v1/account")
    assert response.status_code == 200
    payload = response.json()
    assert payload["connected"] is True
    assert payload["balance"] == 12500.0


def test_performance_and_signal_endpoints(test_client: TestClient) -> None:
    create_trade = test_client.post(
        "/api/v1/trades",
        json={
            "symbol": "XAUUSD",
            "direction": "BUY",
            "entry_price": "3300.00000000",
            "exit_price": "3310.00000000",
            "stop_loss": "3290.00000000",
            "take_profit": "3330.00000000",
            "lot_size": "0.5000",
            "profit_loss": "120.00000000",
            "risk_reward": "1.5000",
            "strategy_name": "gold_strategy_v1",
            "ai_confidence": "82.5000",
            "created_at": "2026-06-27T10:00:00Z",
        },
    )
    assert create_trade.status_code == 201

    perf = test_client.get("/api/v1/performance")
    assert perf.status_code == 200
    perf_payload = perf.json()
    assert perf_payload["total_trades"] == 1
    assert perf_payload["wins"] == 1

    signal = test_client.post(
        "/api/v1/signal",
        json={
            "symbol": "xauusd",
            "direction": "buy",
            "entry_price": "3320.00000000",
            "stop_loss": "3310.00000000",
            "take_profit": "3340.00000000",
            "lot_size": "0.3000",
            "strategy_name": "gold_strategy_v2",
            "ai_confidence": "76.2000",
            "execute_now": False,
        },
    )
    assert signal.status_code == 202
    signal_payload = signal.json()
    assert signal_payload["accepted"] is True
    assert signal_payload["execution_ticket"] is None


def test_train_model_endpoint_with_mocked_training(test_client: TestClient, monkeypatch) -> None:
    from app.api import backend

    @dataclass(frozen=True)
    class FakeTrainResult:
        xgboost_auc: float = 0.71
        lightgbm_auc: float = 0.69
        walk_forward_xgboost_auc_mean: float = 0.66
        walk_forward_lightgbm_auc_mean: float = 0.64
        model_path: str = "ai_engine/models/test_v1"

    monkeypatch.setattr(backend, "train_trade_quality_models", lambda X, y, config: FakeTrainResult())

    rows = []
    for index in range(40):
        rows.append(
            {
                "ema_relationship": 0.2 + index * 0.01,
                "rsi_14": 40.0 + (index % 20),
                "macd": 0.1,
                "stochastic_k": 55.0,
                "stochastic_d": 50.0,
                "atr_14": 8.0,
                "adx": 22.0,
                "market_structure_code": 1.0,
                "doji": 0.0,
                "bullish_engulfing": 1.0,
                "bearish_engulfing": 0.0,
                "session_asian": 0.0,
                "session_london": 1.0,
                "session_newyork": 0.0,
                "spread": 18.0,
                "volatility_10": 35.0,
                "label": 1 if index % 2 == 0 else 0,
            }
        )

    response = test_client.post(
        "/api/v1/train-model",
        json={
            "model_name": "test_v1",
            "test_size": 0.2,
            "rows": rows,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["model_name"] == "test_v1"
    assert payload["xgboost_auc"] == 0.71


def test_auth_structure_when_enabled(test_client: TestClient) -> None:
    previous_required = settings.api_auth_required
    previous_key = settings.api_key
    settings.api_auth_required = True
    settings.api_key = "secret-key"

    try:
        unauthorized = test_client.get("/api/v1/performance")
        assert unauthorized.status_code == 401

        authorized = test_client.get("/api/v1/performance", headers={"X-API-Key": "secret-key"})
        assert authorized.status_code == 200
    finally:
        settings.api_auth_required = previous_required
        settings.api_key = previous_key
