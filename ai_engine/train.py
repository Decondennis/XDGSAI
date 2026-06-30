from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import lightgbm as lgb
import pandas as pd
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier

from ai_engine.evaluate import walk_forward_validate
from ai_engine.features import FEATURE_COLUMNS
from ai_engine.model_manager import ModelManager


@dataclass(frozen=True, slots=True)
class TrainConfig:
    test_size: float = 0.2
    random_state: int = 42
    model_name: str = "trade_quality_v1"


@dataclass(frozen=True, slots=True)
class TrainResult:
    xgboost_auc: float
    lightgbm_auc: float
    walk_forward_xgboost_auc_mean: float
    walk_forward_lightgbm_auc_mean: float
    xgboost_feature_importance: dict[str, float]
    lightgbm_feature_importance: dict[str, float]
    model_path: str


def _time_split(X: pd.DataFrame, y: pd.Series, test_size: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    split_index = int(len(X) * (1 - test_size))
    if split_index <= 1 or split_index >= len(X):
        raise ValueError("Invalid test_size for dataset length")
    return X.iloc[:split_index], X.iloc[split_index:], y.iloc[:split_index], y.iloc[split_index:]


def train_trade_quality_models(
    X: pd.DataFrame,
    y: pd.Series,
    config: TrainConfig | None = None,
    model_manager: ModelManager | None = None,
) -> TrainResult:
    """Trains XGBoost and LightGBM classifiers for trade quality scoring."""

    config = config or TrainConfig()
    manager = model_manager or ModelManager()

    if len(X) < 40:
        raise ValueError("Dataset is too small for robust training")

    X_train, X_test, y_train, y_test = _time_split(X, y, config.test_size)

    xgb_model = XGBClassifier(
        n_estimators=300,
        max_depth=4,
        learning_rate=0.03,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.5,
        reg_lambda=2.0,
        min_child_weight=4,
        random_state=config.random_state,
        eval_metric="logloss",
        n_jobs=1,
    )
    xgb_model.fit(
        X_train,
        y_train,
        eval_set=[(X_test, y_test)],
        verbose=False,
    )

    lgb_model = lgb.LGBMClassifier(
        n_estimators=300,
        max_depth=4,
        learning_rate=0.03,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.5,
        reg_lambda=2.0,
        min_child_samples=20,
        random_state=config.random_state,
        n_jobs=1,
        verbose=-1,
    )
    lgb_model.fit(
        X_train,
        y_train,
        eval_set=[(X_test, y_test)],
        eval_metric="binary_logloss",
    )

    xgb_prob = xgb_model.predict_proba(X_test)[:, 1]
    lgb_prob = lgb_model.predict_proba(X_test)[:, 1]

    xgb_auc = float(roc_auc_score(y_test, xgb_prob))
    lgb_auc = float(roc_auc_score(y_test, lgb_prob))

    wf_xgb = walk_forward_validate(X, y, model_type="xgboost")
    wf_lgb = walk_forward_validate(X, y, model_type="lightgbm")
    wf_xgb_auc_mean = float(sum(item.roc_auc for item in wf_xgb) / len(wf_xgb))
    wf_lgb_auc_mean = float(sum(item.roc_auc for item in wf_lgb) / len(wf_lgb))

    xgb_importance = _feature_importance_from_model(FEATURE_COLUMNS, xgb_model.feature_importances_)
    lgb_importance = _feature_importance_from_model(FEATURE_COLUMNS, lgb_model.feature_importances_)

    model_path = manager.save(
        model_name=config.model_name,
        xgb_model=xgb_model,
        lgbm_model=lgb_model,
        feature_columns=FEATURE_COLUMNS,
        metadata={
            "xgboost_auc": xgb_auc,
            "lightgbm_auc": lgb_auc,
            "walk_forward_xgboost_auc_mean": wf_xgb_auc_mean,
            "walk_forward_lightgbm_auc_mean": wf_lgb_auc_mean,
        },
    )

    return TrainResult(
        xgboost_auc=xgb_auc,
        lightgbm_auc=lgb_auc,
        walk_forward_xgboost_auc_mean=wf_xgb_auc_mean,
        walk_forward_lightgbm_auc_mean=wf_lgb_auc_mean,
        xgboost_feature_importance=xgb_importance,
        lightgbm_feature_importance=lgb_importance,
        model_path=str(model_path),
    )


def _feature_importance_from_model(columns: list[str], values: Any) -> dict[str, float]:
    return {column: float(value) for column, value in zip(columns, values)}
