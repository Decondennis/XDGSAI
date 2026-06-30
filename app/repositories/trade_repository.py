from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.trade import Trade
from app.repositories.base import SQLAlchemyRepository
from app.schemas.trade import TradeCreate


class TradeRepository(SQLAlchemyRepository[Trade, TradeCreate]):
    def __init__(self, db: Session) -> None:
        super().__init__(Trade, db)
