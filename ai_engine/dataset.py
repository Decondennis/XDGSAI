from __future__ import annotations

import pandas as pd

from ai_engine.features import build_feature_frame
from ai_engine.features import select_feature_matrix


def assign_quality_label(reached_r: float, stopped_out: bool) -> int | None:
    """Returns 1 for good trades (+1.5R), 0 for stopped-out trades, else None."""

    if reached_r >= 1.5:
        return 1
    if stopped_out:
        return 0
    return None


def build_labeled_dataset(
    frame: pd.DataFrame,
    reached_r_column: str = "reached_r",
    stopped_out_column: str = "stopped_out",
) -> tuple[pd.DataFrame, pd.Series]:
    """Builds feature matrix and labels for quality classification."""

    if reached_r_column not in frame.columns or stopped_out_column not in frame.columns:
        raise ValueError("Input data must include reached_r and stopped_out columns")

    feature_frame = build_feature_frame(frame)
    labels = frame.apply(
        lambda row: assign_quality_label(float(row[reached_r_column]), bool(row[stopped_out_column])),
        axis=1,
    )

    labeled_mask = labels.notna()
    X = select_feature_matrix(feature_frame[labeled_mask]).reset_index(drop=True)
    y = labels[labeled_mask].astype(int).reset_index(drop=True)
    return X, y
