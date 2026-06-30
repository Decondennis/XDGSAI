from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from data_engine.validator import CandleRecord
from data_engine.validator import CandleValidationError
from data_engine.validator import deduplicate_candles
from data_engine.validator import find_missing_candles
from data_engine.validator import normalize_candle


UTC = ZoneInfo("UTC")


def test_deduplicate_candles_keeps_latest_record() -> None:
    records = [
        CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0, tzinfo=UTC), 1, 3, 1, 2, 10, 2),
        CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0, tzinfo=UTC), 1, 4, 1, 3, 11, 1),
    ]

    result = deduplicate_candles(records)

    assert len(result) == 1
    assert result[0].high == 4
    assert result[0].close == 3


def test_find_missing_candles_returns_gap_timestamps() -> None:
    records = [
        CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0, tzinfo=UTC), 1, 3, 1, 2, 10, 2),
        CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 12, 0, tzinfo=UTC), 1, 3, 1, 2, 10, 2),
    ]

    missing = find_missing_candles(records, "H1")

    assert missing == [datetime(2026, 6, 27, 11, 0, tzinfo=UTC)]


def test_normalize_candle_rejects_invalid_range() -> None:
    with pytest.raises(CandleValidationError):
        normalize_candle(
            CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0), 5, 3, 1, 2, 10, 2)
        )
