from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMModel


class TradeFeatureBase(BaseModel):
    ema50: Decimal | None = None
    ema200: Decimal | None = None
    rsi: Decimal | None = None
    stochastic_k: Decimal | None = None
    stochastic_d: Decimal | None = None
    atr: Decimal | None = None
    adx: Decimal | None = None
    market_session: str | None = None


class TradeFeatureCreate(TradeFeatureBase):
    trade_id: int


class TradeFeatureUpdate(TradeFeatureBase):
    trade_id: int | None = None


class TradeFeatureRead(ORMModel, TradeFeatureBase):
    id: int
    trade_id: int
