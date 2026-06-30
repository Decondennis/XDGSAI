from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from datetime import timedelta
from zoneinfo import ZoneInfo


UTC = ZoneInfo("UTC")
SUPPORTED_SYMBOLS = {"XAUUSD"}
TIMEFRAME_MINUTES = {
    "M15": 15,
    "H1": 60,
    "H4": 240,
    "D1": 1440,
}


@dataclass(frozen=True, slots=True)
class CandleRecord:
    symbol: str
    timeframe: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    spread: int | None = None


class CandleValidationError(ValueError):
    """Raised when candle data cannot be validated."""


def validate_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if normalized not in SUPPORTED_SYMBOLS:
        raise CandleValidationError(f"Unsupported symbol: {symbol}")
    return normalized


def validate_timeframe(timeframe: str) -> str:
    normalized = timeframe.strip().upper()
    if normalized not in TIMEFRAME_MINUTES:
        raise CandleValidationError(f"Unsupported timeframe: {timeframe}")
    return normalized


def timeframe_delta(timeframe: str) -> timedelta:
    normalized = validate_timeframe(timeframe)
    return timedelta(minutes=TIMEFRAME_MINUTES[normalized])


def ensure_utc_timestamp(timestamp: datetime) -> datetime:
    if timestamp.tzinfo is None:
        return timestamp.replace(tzinfo=UTC)
    return timestamp.astimezone(UTC)


def normalize_candle(record: CandleRecord) -> CandleRecord:
    symbol = validate_symbol(record.symbol)
    timeframe = validate_timeframe(record.timeframe)
    timestamp = ensure_utc_timestamp(record.timestamp)

    if record.low > record.high:
        raise CandleValidationError("Candle low cannot be greater than high")
    if not (record.low <= record.open <= record.high):
        raise CandleValidationError("Candle open must be within low/high range")
    if not (record.low <= record.close <= record.high):
        raise CandleValidationError("Candle close must be within low/high range")
    if record.volume < 0:
        raise CandleValidationError("Candle volume cannot be negative")
    if record.spread is not None and record.spread < 0:
        raise CandleValidationError("Candle spread cannot be negative")

    return CandleRecord(
        symbol=symbol,
        timeframe=timeframe,
        timestamp=timestamp,
        open=record.open,
        high=record.high,
        low=record.low,
        close=record.close,
        volume=record.volume,
        spread=record.spread,
    )


def deduplicate_candles(records: list[CandleRecord]) -> list[CandleRecord]:
    deduplicated: dict[tuple[str, str, datetime], CandleRecord] = {}
    for record in records:
        normalized = normalize_candle(record)
        deduplicated[(normalized.symbol, normalized.timeframe, normalized.timestamp)] = normalized
    return sorted(deduplicated.values(), key=lambda item: item.timestamp)


def find_missing_candles(records: list[CandleRecord], timeframe: str) -> list[datetime]:
    normalized_records = deduplicate_candles(records)
    if len(normalized_records) < 2:
        return []

    expected_step = timeframe_delta(timeframe)
    missing: list[datetime] = []
    for current, nxt in zip(normalized_records, normalized_records[1:]):
        candidate = current.timestamp + expected_step
        while candidate < nxt.timestamp:
            missing.append(candidate)
            candidate += expected_step
    return missing
