from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.trade_feature import TradeFeature
from app.repositories.base import SQLAlchemyRepository
from app.schemas.trade_feature import TradeFeatureCreate


class TradeFeatureRepository(SQLAlchemyRepository[TradeFeature, TradeFeatureCreate]):
    def __init__(self, db: Session) -> None:
        super().__init__(TradeFeature, db)
