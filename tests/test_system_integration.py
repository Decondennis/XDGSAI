from __future__ import annotations

from dataclasses import dataclass

from fastapi.testclient import TestClient


def _train_rows(size: int = 40) -> list[dict[str, float | int]]:
    rows: list[dict[str, float | int]] = []
    for index in range(size):
        rows.append(
            {
                "ema_relationship": 0.15 + index * 0.002,
                "rsi_14": 35.0 + (index % 20),
                "macd": 0.1,
                "stochastic_k": 52.0,
                "stochastic_d": 49.0,
                "atr_14": 8.0,
                "adx": 24.0,
                "market_structure_code": 1.0,
                "doji": 0.0,
                "bullish_engulfing": 1.0,
                "bearish_engulfing": 0.0,
                "session_asian": 0.0,
                "session_london": 1.0,
                "session_newyork": 0.0,
                "spread": 18.0,
                "volatility_10": 30.0,
                "label": 1 if index % 2 == 0 else 0,
            }
        )
    return rows


def test_system_integration_signal_trade_and_performance_flow(test_client: TestClient) -> None:
    signal_response = test_client.post(
        "/api/v1/signal",
        json={
            "symbol": "xauusd",
            "direction": "buy",
            "entry_price": "3320.00000000",
            "stop_loss": "3310.00000000",
            "take_profit": "3340.00000000",
            "lot_size": "0.2000",
            "strategy_name": "gold_strategy_integration",
            "ai_confidence": "77.2000",
            "execute_now": False,
        },
    )
    assert signal_response.status_code == 202
    signal_payload = signal_response.json()
    trade_id = signal_payload["trade_id"]

    list_response = test_client.get("/api/v1/trades")
    assert list_response.status_code == 200
    trades = list_response.json()
    assert len(trades) == 1
    assert trades[0]["symbol"] == "XAUUSD"

    update_response = test_client.put(
        f"/api/v1/trades/{trade_id}",
        json={
            "exit_price": "3334.00000000",
            "profit_loss": "140.00000000",
            "risk_reward": "1.8000",
        },
    )
    assert update_response.status_code == 200

    perf_response = test_client.get("/api/v1/performance")
    assert perf_response.status_code == 200
    perf_payload = perf_response.json()
    assert perf_payload["total_trades"] == 1
    assert perf_payload["wins"] == 1
    assert perf_payload["win_rate"] == 100.0


def test_system_integration_account_endpoint_with_mocked_mt5(test_client: TestClient, monkeypatch) -> None:
    from app.api import backend

    class FakeConnection:
        def connect(self) -> None:
            return None

        def disconnect(self) -> None:
            return None

    monkeypatch.setattr(backend, "MT5Connection", FakeConnection)
    monkeypatch.setattr(backend, "get_balance", lambda _connection: 9800.0)

    response = test_client.get("/api/v1/account")
    assert response.status_code == 200
    payload = response.json()
    assert payload == {"balance": 9800.0, "connected": True}


def test_system_integration_train_model_contract(test_client: TestClient, monkeypatch) -> None:
    from app.api import backend

    @dataclass(frozen=True)
    class FakeTrainResult:
        xgboost_auc: float = 0.73
        lightgbm_auc: float = 0.7
        walk_forward_xgboost_auc_mean: float = 0.67
        walk_forward_lightgbm_auc_mean: float = 0.65
        model_path: str = "ai_engine/models/audit_model"

    monkeypatch.setattr(backend, "train_trade_quality_models", lambda X, y, config: FakeTrainResult())

    response = test_client.post(
        "/api/v1/train-model",
        json={
            "model_name": "audit_model",
            "test_size": 0.2,
            "rows": _train_rows(),
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["model_name"] == "audit_model"
    assert payload["xgboost_auc"] == 0.73
    assert len(payload["feature_columns"]) > 10
