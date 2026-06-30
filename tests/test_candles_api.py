from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_update_and_delete_candle(test_client: TestClient) -> None:
    create_response = test_client.post(
        "/api/v1/candles",
        json={
            "symbol": "XAUUSD",
            "timeframe": "H1",
            "timestamp": "2026-06-27T10:00:00Z",
            "open": "3320.10000000",
            "high": "3335.50000000",
            "low": "3318.70000000",
            "close": "3330.20000000",
            "volume": "1450.00",
            "spread": 18,
        },
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["symbol"] == "XAUUSD"

    list_response = test_client.get("/api/v1/candles")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    update_response = test_client.put(
        f"/api/v1/candles/{created['id']}",
        json={"close": "3331.80000000", "spread": 15},
    )
    assert update_response.status_code == 200
    assert update_response.json()["close"] == "3331.80000000"

    delete_response = test_client.delete(f"/api/v1/candles/{created['id']}")
    assert delete_response.status_code == 204
