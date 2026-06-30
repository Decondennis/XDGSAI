from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.trade import Trade
from app.repositories.trade_repository import TradeRepository
from app.schemas.trade import TradeCreate
from app.schemas.trade import TradeUpdate
from app.services.base_service import CRUDService


class TradeService(CRUDService[Trade, TradeCreate, TradeUpdate]):
    def __init__(self, db: Session) -> None:
        super().__init__(TradeRepository(db))
