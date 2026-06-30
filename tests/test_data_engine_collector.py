from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models import MarketCandle
from data_engine.collector import MT5CollectorError
from data_engine.collector import MT5HistoricalDataCollector


UTC = ZoneInfo("UTC")


class FakeMT5Client:
    TIMEFRAME_M15 = 15
    TIMEFRAME_H1 = 60
    TIMEFRAME_H4 = 240
    TIMEFRAME_D1 = 1440

    def __init__(self, initialize_failures: int = 0, rates_failures: int = 0) -> None:
        self.initialize_failures = initialize_failures
        self.rates_failures = rates_failures
        self.shutdown_called = False

    def initialize(self) -> bool:
        if self.initialize_failures > 0:
            self.initialize_failures -= 1
            return False
        return True

    def shutdown(self) -> None:
        self.shutdown_called = True

    def last_error(self) -> tuple[int, str]:
        return (500, "simulated failure")

    def copy_rates_range(self, symbol: str, timeframe: int, start: datetime, end: datetime) -> list[dict] | None:
        if self.rates_failures > 0:
            self.rates_failures -= 1
            return None
        return [
            {
                "time": int(datetime(2026, 6, 27, 10, 0, tzinfo=UTC).timestamp()),
                "open": 3320.1,
                "high": 3335.5,
                "low": 3318.7,
                "close": 3330.2,
                "tick_volume": 1450,
                "spread": 18,
            }
        ]


def build_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def test_collector_retries_and_stores_rows() -> None:
    session_factory = build_session_factory()
    collector = MT5HistoricalDataCollector(
        session_factory=session_factory,
        mt5_client=FakeMT5Client(initialize_failures=1, rates_failures=1),
        retry_attempts=3,
        retry_delay_seconds=0,
    )

    result = collector.collect("XAUUSD", "H1", datetime(2026, 6, 27, 0, 0), datetime(2026, 6, 28, 0, 0))

    session = session_factory()
    try:
        stored_rows = session.query(MarketCandle).all()
        assert result.candles_downloaded == 1
        assert result.candles_stored == 1
        assert len(stored_rows) == 1
    finally:
        session.close()


def test_collector_raises_when_retries_are_exhausted() -> None:
    collector = MT5HistoricalDataCollector(
        session_factory=build_session_factory(),
        mt5_client=FakeMT5Client(initialize_failures=5),
        retry_attempts=2,
        retry_delay_seconds=0,
    )

    with pytest.raises(MT5CollectorError):
        collector.collect("XAUUSD", "H1", datetime(2026, 6, 27, 0, 0), datetime(2026, 6, 28, 0, 0))
