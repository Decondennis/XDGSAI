from __future__ import annotations

import logging
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.candle import MarketCandle
from data_engine.validator import CandleRecord
from data_engine.validator import deduplicate_candles

logger = logging.getLogger(__name__)


class CandleProcessor:
    """Normalizes and stores candle records for reuse by other modules."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def store(self, records: list[CandleRecord]) -> int:
        unique_records = deduplicate_candles(records)
        stored_count = 0

        for record in unique_records:
            existing = (
                self.db_session.query(MarketCandle)
                .filter_by(
                    symbol=record.symbol,
                    timeframe=record.timeframe,
                    timestamp=record.timestamp,
                )
                .one_or_none()
            )

            if existing is None:
                existing = MarketCandle(
                    symbol=record.symbol,
                    timeframe=record.timeframe,
                    timestamp=record.timestamp,
                    open=Decimal(str(record.open)),
                    high=Decimal(str(record.high)),
                    low=Decimal(str(record.low)),
                    close=Decimal(str(record.close)),
                    volume=Decimal(str(record.volume)),
                    spread=record.spread,
                )
                self.db_session.add(existing)
            else:
                existing.open = Decimal(str(record.open))
                existing.high = Decimal(str(record.high))
                existing.low = Decimal(str(record.low))
                existing.close = Decimal(str(record.close))
                existing.volume = Decimal(str(record.volume))
                existing.spread = record.spread

            stored_count += 1

        self.db_session.commit()
        logger.info("Stored %s candle rows", stored_count)
        return stored_count
