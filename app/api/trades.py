from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Response
from fastapi import status
from sqlalchemy.orm import Session

from app.database.session import get_db_session
from app.core.security import require_api_key
from app.schemas.trade import TradeCreate
from app.schemas.trade import TradeRead
from app.schemas.trade import TradeUpdate
from app.services.trade_service import TradeService

router = APIRouter(prefix="/trades", tags=["trades"], dependencies=[Depends(require_api_key)])


@router.get("", response_model=list[TradeRead])
def list_trades(db: Session = Depends(get_db_session)) -> list[TradeRead]:
    return TradeService(db).list()


@router.get("/{trade_id}", response_model=TradeRead)
def get_trade(trade_id: int, db: Session = Depends(get_db_session)) -> TradeRead:
    trade = TradeService(db).get(trade_id)
    if trade is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade not found")
    return trade


@router.post("", response_model=TradeRead, status_code=status.HTTP_201_CREATED)
def create_trade(payload: TradeCreate, db: Session = Depends(get_db_session)) -> TradeRead:
    return TradeService(db).create(payload)


@router.put("/{trade_id}", response_model=TradeRead)
def update_trade(trade_id: int, payload: TradeUpdate, db: Session = Depends(get_db_session)) -> TradeRead:
    trade = TradeService(db).update(trade_id, payload)
    if trade is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade not found")
    return trade


@router.delete("/{trade_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_trade(trade_id: int, db: Session = Depends(get_db_session)) -> Response:
    deleted = TradeService(db).delete(trade_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trade not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
