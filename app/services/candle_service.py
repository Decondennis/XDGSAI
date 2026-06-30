from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.candle import MarketCandle
from app.repositories.candle_repository import MarketCandleRepository
from app.schemas.candle import MarketCandleCreate
from app.schemas.candle import MarketCandleUpdate
from app.services.base_service import CRUDService


class MarketCandleService(CRUDService[MarketCandle, MarketCandleCreate, MarketCandleUpdate]):
    def __init__(self, db: Session) -> None:
        super().__init__(MarketCandleRepository(db))
