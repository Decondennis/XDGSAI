from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.trade_feature import TradeFeature
from app.repositories.trade_feature_repository import TradeFeatureRepository
from app.schemas.trade_feature import TradeFeatureCreate
from app.schemas.trade_feature import TradeFeatureUpdate
from app.services.base_service import CRUDService


class TradeFeatureService(CRUDService[TradeFeature, TradeFeatureCreate, TradeFeatureUpdate]):
    def __init__(self, db: Session) -> None:
        super().__init__(TradeFeatureRepository(db))
