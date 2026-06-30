from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models import MarketCandle
from data_engine.processor import CandleProcessor
from data_engine.validator import CandleRecord


UTC = ZoneInfo("UTC")


def test_processor_stores_unique_candles() -> None:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)
    session = session_factory()

    try:
        processor = CandleProcessor(session)
        stored = processor.store(
            [
                CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0, tzinfo=UTC), 1, 3, 1, 2, 10, 2),
                CandleRecord("XAUUSD", "H1", datetime(2026, 6, 27, 10, 0, tzinfo=UTC), 1, 4, 1, 3, 11, 1),
            ]
        )

        rows = session.query(MarketCandle).all()

        assert stored == 1
        assert len(rows) == 1
        assert str(rows[0].high) == "4.00000000"
    finally:
        session.close()
