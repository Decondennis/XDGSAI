from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_and_fetch_ai_model_version(test_client: TestClient) -> None:
    create_response = test_client.post(
        "/api/v1/ai-model-versions",
        json={
            "model_name": "trend-classifier",
            "version": "1.0.0",
            "accuracy": 0.8125,
            "training_date": "2026-06-27T12:00:00Z",
            "parameters": {"window": 200, "features": ["ema50", "rsi", "adx"]},
        },
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["model_name"] == "trend-classifier"

    get_response = test_client.get(f"/api/v1/ai-model-versions/{created['id']}")
    assert get_response.status_code == 200
    fetched = get_response.json()
    assert fetched["parameters"]["window"] == 200
