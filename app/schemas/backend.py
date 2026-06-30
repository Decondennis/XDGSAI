from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import field_validator
from pydantic import model_validator

from ai_engine.features import FEATURE_COLUMNS


class ErrorResponse(BaseModel):
    error: str
    detail: str | list[dict[str, object]]


class AccountResponse(BaseModel):
    balance: float
    connected: bool


class PerformanceResponse(BaseModel):
    total_trades: int
    wins: int
    losses: int
    win_rate: float
    gross_profit: float
    gross_loss: float
    net_profit: float


class SignalRequest(BaseModel):
    symbol: str = Field(min_length=3, max_length=20)
    direction: str
    entry_price: Decimal = Field(gt=0)
    stop_loss: Decimal = Field(gt=0)
    take_profit: Decimal = Field(gt=0)
    lot_size: Decimal = Field(gt=0, le=100)
    strategy_name: str = Field(min_length=2, max_length=100)
    ai_confidence: Decimal | None = Field(default=None, ge=0, le=100)
    execute_now: bool = False

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("direction")
    @classmethod
    def normalize_direction(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in {"BUY", "SELL"}:
            raise ValueError("direction must be BUY or SELL")
        return normalized

    @model_validator(mode="after")
    def validate_price_levels(self) -> SignalRequest:
        if self.direction == "BUY":
            if self.stop_loss >= self.entry_price:
                raise ValueError("BUY stop_loss must be below entry_price")
            if self.take_profit <= self.entry_price:
                raise ValueError("BUY take_profit must be above entry_price")
            return self

        if self.stop_loss <= self.entry_price:
            raise ValueError("SELL stop_loss must be above entry_price")
        if self.take_profit >= self.entry_price:
            raise ValueError("SELL take_profit must be below entry_price")
        return self


class SignalResponse(BaseModel):
    accepted: bool
    trade_id: int
    execution_ticket: int | None = None
    message: str


class TrainRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ema_relationship: float
    rsi_14: float
    macd: float
    stochastic_k: float
    stochastic_d: float
    atr_14: float
    adx: float
    market_structure_code: float
    doji: float
    bullish_engulfing: float
    bearish_engulfing: float
    session_asian: float
    session_london: float
    session_newyork: float
    spread: float
    volatility_10: float
    label: int = Field(ge=0, le=1)


class TrainModelRequest(BaseModel):
    model_name: str = Field(min_length=3, max_length=64)
    test_size: float = Field(default=0.2, gt=0.05, lt=0.5)
    rows: list[TrainRow] = Field(min_length=40)


class TrainModelResponse(BaseModel):
    model_name: str
    model_path: str
    xgboost_auc: float
    lightgbm_auc: float
    walk_forward_xgboost_auc_mean: float
    walk_forward_lightgbm_auc_mean: float
    feature_columns: list[str] = FEATURE_COLUMNS
    trained_at: datetime
