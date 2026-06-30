from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ai_engine.dataset import build_labeled_dataset
from ai_engine.evaluate import walk_forward_validate
from ai_engine.features import FEATURE_COLUMNS
from ai_engine.features import build_feature_frame
from ai_engine.model_manager import ModelManager
from ai_engine.predict import TradeQualityPredictor
from ai_engine.train import TrainConfig
from ai_engine.train import train_trade_quality_models


def build_training_frame(rows: int = 180) -> pd.DataFrame:
    timestamps = pd.date_range("2026-01-01", periods=rows, freq="h", tz="UTC")
    base = np.linspace(3300, 3375, rows)
    oscillation = np.sin(np.arange(rows) / 6) * 4
    close = base + oscillation
    open_price = np.roll(close, 1)
    open_price[0] = close[0] - 1
    high = np.maximum(open_price, close) + 2
    low = np.minimum(open_price, close) - 2

    ema_200 = pd.Series(close).rolling(20, min_periods=1).mean().to_numpy()
    ema_50 = ema_200 + np.sin(np.arange(rows) / 8)
    rsi = np.clip(50 + np.sin(np.arange(rows) / 5) * 20, 5, 95)
    macd = np.sin(np.arange(rows) / 9)
    stoch_k = np.clip(50 + np.sin(np.arange(rows) / 4) * 35, 1, 99)
    stoch_d = np.clip(50 + np.cos(np.arange(rows) / 4) * 35, 1, 99)
    atr = np.full(rows, 8.0) + np.sin(np.arange(rows) / 10)
    adx = np.clip(20 + np.sin(np.arange(rows) / 7) * 10, 5, 60)
    spread = np.full(rows, 18.0)

    reached_r = np.where((rsi > 55) & (adx > 20), 1.8, 0.9)
    stopped_out = reached_r < 1.5

    return pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": open_price,
            "high": high,
            "low": low,
            "close": close,
            "ema_50": ema_50,
            "ema_200": ema_200,
            "rsi_14": rsi,
            "macd": macd,
            "stochastic_k": stoch_k,
            "stochastic_d": stoch_d,
            "atr_14": atr,
            "adx": adx,
            "market_structure": np.where(np.sin(np.arange(rows) / 3) > 0, "HH", "LL"),
            "spread": spread,
            "reached_r": reached_r,
            "stopped_out": stopped_out,
        }
    )


def test_build_feature_frame_creates_required_columns() -> None:
    frame = build_training_frame(80)
    features = build_feature_frame(frame)

    for column in FEATURE_COLUMNS:
        assert column in features.columns


def test_dataset_builder_creates_binary_labels() -> None:
    frame = build_training_frame(80)
    X, y = build_labeled_dataset(frame)

    assert len(X) == len(y)
    assert set(y.unique()).issubset({0, 1})


def test_train_predict_and_model_save_cycle(tmp_path: Path) -> None:
    frame = build_training_frame(180)
    X, y = build_labeled_dataset(frame)

    manager = ModelManager(tmp_path / "models")
    result = train_trade_quality_models(
        X,
        y,
        config=TrainConfig(model_name="quality_test", test_size=0.25),
        model_manager=manager,
    )

    assert result.xgboost_auc >= 0.5
    assert result.lightgbm_auc >= 0.5
    assert result.walk_forward_xgboost_auc_mean >= 0.5
    assert result.walk_forward_lightgbm_auc_mean >= 0.5

    predictor = TradeQualityPredictor(model_name="quality_test", model_manager=manager)
    confidence = predictor.predict_confidence(frame.tail(20))

    assert 0.0 <= confidence <= 100.0


def test_walk_forward_validation_runs_for_both_models() -> None:
    frame = build_training_frame(120)
    X, y = build_labeled_dataset(frame)

    xgb_results = walk_forward_validate(X, y, model_type="xgboost", n_splits=3)
    lgb_results = walk_forward_validate(X, y, model_type="lightgbm", n_splits=3)

    assert len(xgb_results) == 3
    assert len(lgb_results) == 3
