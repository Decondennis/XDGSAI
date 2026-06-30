from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Response
from fastapi import status
from sqlalchemy.orm import Session

from app.database.session import get_db_session
from app.schemas.trade_feature import TradeFeatureCreate
from app.schemas.trade_feature import TradeFeatureRead
from app.schemas.trade_feature import TradeFeatureUpdate
from app.services.trade_feature_service import TradeFeatureService

router = APIRouter(prefix="/trade-features", tags=["trade-features"])


@router.get("", response_model=list[TradeFeatureRead])
def list_trade_features(db: Session = Depends(get_db_session)) -> list[TradeFeatureRead]:
    return TradeFeatureService(db).list()


@router.get("/{feature_id}", response_model=TradeFeatureRead)
def get_trade_feature(feature_id: int, db: Session = Depends(get_db_session)) -> TradeFeatureRead:
    feature = TradeFeatureService(db).get(feature_id)
    if feature is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade feature not found")
    return feature


@router.post("", response_model=TradeFeatureRead, status_code=status.HTTP_201_CREATED)
def create_trade_feature(payload: TradeFeatureCreate, db: Session = Depends(get_db_session)) -> TradeFeatureRead:
    return TradeFeatureService(db).create(payload)


@router.put("/{feature_id}", response_model=TradeFeatureRead)
def update_trade_feature(
    feature_id: int,
    payload: TradeFeatureUpdate,
    db: Session = Depends(get_db_session),
) -> TradeFeatureRead:
    feature = TradeFeatureService(db).update(feature_id, payload)
    if feature is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade feature not found")
    return feature


@router.delete("/{feature_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_trade_feature(feature_id: int, db: Session = Depends(get_db_session)) -> Response:
    deleted = TradeFeatureService(db).delete(feature_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade feature not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
