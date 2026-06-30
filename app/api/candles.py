from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Response
from fastapi import status
from sqlalchemy.orm import Session

from app.database.session import get_db_session
from app.schemas.candle import MarketCandleCreate
from app.schemas.candle import MarketCandleRead
from app.schemas.candle import MarketCandleUpdate
from app.services.candle_service import MarketCandleService

router = APIRouter(prefix="/candles", tags=["candles"])


@router.get("", response_model=list[MarketCandleRead])
def list_candles(db: Session = Depends(get_db_session)) -> list[MarketCandleRead]:
    return MarketCandleService(db).list()


@router.get("/{candle_id}", response_model=MarketCandleRead)
def get_candle(candle_id: int, db: Session = Depends(get_db_session)) -> MarketCandleRead:
    candle = MarketCandleService(db).get(candle_id)
    if candle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candle not found")
    return candle


@router.post("", response_model=MarketCandleRead, status_code=status.HTTP_201_CREATED)
def create_candle(payload: MarketCandleCreate, db: Session = Depends(get_db_session)) -> MarketCandleRead:
    return MarketCandleService(db).create(payload)


@router.put("/{candle_id}", response_model=MarketCandleRead)
def update_candle(
    candle_id: int,
    payload: MarketCandleUpdate,
    db: Session = Depends(get_db_session),
) -> MarketCandleRead:
    candle = MarketCandleService(db).update(candle_id, payload)
    if candle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candle not found")
    return candle


@router.delete("/{candle_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_candle(candle_id: int, db: Session = Depends(get_db_session)) -> Response:
    deleted = MarketCandleService(db).delete(candle_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candle not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
