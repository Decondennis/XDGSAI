from __future__ import annotations

from dataclasses import dataclass

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import f1_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from xgboost import XGBClassifier


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    roc_auc: float
    precision: float
    recall: float
    f1: float


def evaluate_predictions(y_true: pd.Series, y_prob: np.ndarray, threshold: float = 0.5) -> EvaluationResult:
    y_pred = (y_prob >= threshold).astype(int)
    roc_auc = 0.5 if y_true.nunique() < 2 else float(roc_auc_score(y_true, y_prob))
    return EvaluationResult(
        roc_auc=roc_auc,
        precision=float(precision_score(y_true, y_pred, zero_division=0)),
        recall=float(recall_score(y_true, y_pred, zero_division=0)),
        f1=float(f1_score(y_true, y_pred, zero_division=0)),
    )


def walk_forward_validate(
    X: pd.DataFrame,
    y: pd.Series,
    model_type: str,
    n_splits: int = 4,
) -> list[EvaluationResult]:
    """Performs walk-forward validation to reduce temporal leakage risk."""

    if model_type not in {"xgboost", "lightgbm"}:
        raise ValueError("model_type must be 'xgboost' or 'lightgbm'")

    if len(X) < n_splits + 2:
        raise ValueError("Not enough rows for walk-forward validation")

    base_model = (
        XGBClassifier(
            n_estimators=120,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.5,
            reg_lambda=2.0,
            random_state=42,
            eval_metric="logloss",
            n_jobs=1,
        )
        if model_type == "xgboost"
        else lgb.LGBMClassifier(
            n_estimators=120,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.5,
            reg_lambda=2.0,
            random_state=42,
            n_jobs=1,
            verbose=-1,
        )
    )

    splitter = TimeSeriesSplit(n_splits=n_splits)
    results: list[EvaluationResult] = []

    for train_idx, test_idx in splitter.split(X):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        # Skip folds that cannot produce meaningful AUC due to class collapse.
        if y_train.nunique() < 2 or y_test.nunique() < 2:
            continue

        model = clone(base_model)
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
        results.append(evaluate_predictions(y_test, y_prob))

    if not results:
        return [EvaluationResult(roc_auc=0.5, precision=0.0, recall=0.0, f1=0.0)]

    return results
