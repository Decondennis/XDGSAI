from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMModel


class MarketCandleBase(BaseModel):
    symbol: str
    timeframe: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    spread: int | None = None


class MarketCandleCreate(MarketCandleBase):
    pass


class MarketCandleUpdate(BaseModel):
    symbol: str | None = None
    timeframe: str | None = None
    timestamp: datetime | None = None
    open: Decimal | None = None
    high: Decimal | None = None
    low: Decimal | None = None
    close: Decimal | None = None
    volume: Decimal | None = None
    spread: int | None = None


class MarketCandleRead(ORMModel, MarketCandleBase):
    id: int
