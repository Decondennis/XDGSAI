from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib


class ModelManager:
    """Handles versioned model save/load operations."""

    def __init__(self, base_path: str | Path = "ai_engine/models") -> None:
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        model_name: str,
        xgb_model: Any,
        lgbm_model: Any,
        feature_columns: list[str],
        metadata: dict[str, Any],
    ) -> Path:
        model_dir = self.base_path / model_name
        model_dir.mkdir(parents=True, exist_ok=True)

        joblib.dump(xgb_model, model_dir / "xgboost.joblib")
        joblib.dump(lgbm_model, model_dir / "lightgbm.joblib")

        info = {
            "feature_columns": feature_columns,
            "metadata": metadata,
        }
        (model_dir / "metadata.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        return model_dir

    def load(self, model_name: str) -> dict[str, Any]:
        model_dir = self.base_path / model_name
        if not model_dir.exists():
            raise FileNotFoundError(f"Model directory not found: {model_dir}")

        xgb_model = joblib.load(model_dir / "xgboost.joblib")
        lgbm_model = joblib.load(model_dir / "lightgbm.joblib")
        metadata = json.loads((model_dir / "metadata.json").read_text(encoding="utf-8"))

        return {
            "xgboost": xgb_model,
            "lightgbm": lgbm_model,
            "feature_columns": metadata["feature_columns"],
            "metadata": metadata["metadata"],
        }
