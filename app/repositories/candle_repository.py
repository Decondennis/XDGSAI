from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.candle import MarketCandle
from app.repositories.base import SQLAlchemyRepository
from app.schemas.candle import MarketCandleCreate


class MarketCandleRepository(SQLAlchemyRepository[MarketCandle, MarketCandleCreate]):
    def __init__(self, db: Session) -> None:
        super().__init__(MarketCandle, db)
