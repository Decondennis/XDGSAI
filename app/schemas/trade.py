from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMModel


class TradeBase(BaseModel):
    symbol: str
    direction: str
    entry_price: Decimal
    exit_price: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    lot_size: Decimal
    profit_loss: Decimal | None = None
    risk_reward: Decimal | None = None
    strategy_name: str
    ai_confidence: Decimal | None = None
    created_at: datetime


class TradeCreate(TradeBase):
    pass


class TradeUpdate(BaseModel):
    symbol: str | None = None
    direction: str | None = None
    entry_price: Decimal | None = None
    exit_price: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    lot_size: Decimal | None = None
    profit_loss: Decimal | None = None
    risk_reward: Decimal | None = None
    strategy_name: str | None = None
    ai_confidence: Decimal | None = None
    created_at: datetime | None = None


class TradeRead(ORMModel, TradeBase):
    id: int
