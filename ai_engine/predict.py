from __future__ import annotations

import pandas as pd

from ai_engine.features import build_feature_frame
from ai_engine.model_manager import ModelManager


class TradeQualityPredictor:
    """Loads trained models and returns trade-quality confidence scores (0-100)."""

    def __init__(self, model_name: str = "trade_quality_v1", model_manager: ModelManager | None = None) -> None:
        manager = model_manager or ModelManager()
        loaded = manager.load(model_name)
        self.xgb_model = loaded["xgboost"]
        self.feature_columns = loaded["feature_columns"]

    def predict_confidence(self, frame: pd.DataFrame) -> float:
        features = build_feature_frame(frame)
        latest = features[self.feature_columns].tail(1)
        probability = float(self.xgb_model.predict_proba(latest)[:, 1][0])
        return max(0.0, min(100.0, probability * 100.0))
