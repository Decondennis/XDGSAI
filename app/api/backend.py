from __future__ import annotations

from datetime import UTC
from datetime import datetime
from decimal import Decimal

import pandas as pd
from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_engine.features import FEATURE_COLUMNS
from ai_engine.features import select_feature_matrix
from ai_engine.train import TrainConfig
from ai_engine.train import train_trade_quality_models
from app.core.security import require_api_key
from app.database.session import get_db_session
from app.models.trade import Trade
from app.schemas.backend import AccountResponse
from app.schemas.backend import PerformanceResponse
from app.schemas.backend import SignalRequest
from app.schemas.backend import SignalResponse
from app.schemas.backend import TrainModelRequest
from app.schemas.backend import TrainModelResponse
from app.schemas.trade import TradeCreate
from app.services.trade_service import TradeService
from mt5_connector.account import MT5AccountError
from mt5_connector.account import get_balance
from mt5_connector.connection import MT5Connection
from mt5_connector.connection import MT5ConnectionError
from mt5_connector.orders import MT5OrderError
from mt5_connector.orders import send_buy
from mt5_connector.orders import send_sell


router = APIRouter(tags=["backend"])


@router.get("/account", response_model=AccountResponse, dependencies=[Depends(require_api_key)])
def account() -> AccountResponse:
    connection = MT5Connection()
    try:
        connection.connect()
        balance = get_balance(connection)
        return AccountResponse(balance=balance, connected=True)
    except (MT5ConnectionError, MT5AccountError) as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    finally:
        connection.disconnect()


@router.get("/performance", response_model=PerformanceResponse, dependencies=[Depends(require_api_key)])
def performance(db: Session = Depends(get_db_session)) -> PerformanceResponse:
    trades = db.scalars(select(Trade)).all()
    total = len(trades)
    wins = sum(1 for trade in trades if (trade.profit_loss or Decimal("0")) > 0)
    losses = sum(1 for trade in trades if (trade.profit_loss or Decimal("0")) < 0)

    gross_profit = float(sum((trade.profit_loss or Decimal("0")) for trade in trades if (trade.profit_loss or 0) > 0))
    gross_loss = float(sum((trade.profit_loss or Decimal("0")) for trade in trades if (trade.profit_loss or 0) < 0))
    net_profit = gross_profit + gross_loss
    win_rate = (wins / total) * 100 if total > 0 else 0.0

    return PerformanceResponse(
        total_trades=total,
        wins=wins,
        losses=losses,
        win_rate=round(win_rate, 4),
        gross_profit=round(gross_profit, 8),
        gross_loss=round(gross_loss, 8),
        net_profit=round(net_profit, 8),
    )


@router.post(
    "/signal",
    response_model=SignalResponse,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(require_api_key)],
)
def post_signal(payload: SignalRequest, db: Session = Depends(get_db_session)) -> SignalResponse:
    trade = TradeService(db).create(
        TradeCreate(
            symbol=payload.symbol,
            direction=payload.direction,
            entry_price=payload.entry_price,
            exit_price=None,
            stop_loss=payload.stop_loss,
            take_profit=payload.take_profit,
            lot_size=payload.lot_size,
            profit_loss=None,
            risk_reward=None,
            strategy_name=payload.strategy_name,
            ai_confidence=payload.ai_confidence,
            created_at=datetime.now(tz=UTC),
        )
    )

    if not payload.execute_now:
        return SignalResponse(
            accepted=True,
            trade_id=trade.id,
            execution_ticket=None,
            message="Signal accepted for review; execution skipped",
        )

    connection = MT5Connection()
    try:
        connection.connect()
        if payload.direction == "BUY":
            ticket = send_buy(
                connection,
                symbol=payload.symbol,
                volume=float(payload.lot_size),
                stop_loss=float(payload.stop_loss),
                take_profit=float(payload.take_profit),
            )
        else:
            ticket = send_sell(
                connection,
                symbol=payload.symbol,
                volume=float(payload.lot_size),
                stop_loss=float(payload.stop_loss),
                take_profit=float(payload.take_profit),
            )
    except (MT5ConnectionError, MT5OrderError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Signal stored as trade {trade.id} but execution failed: {exc}",
        ) from exc
    finally:
        connection.disconnect()

    return SignalResponse(
        accepted=True,
        trade_id=trade.id,
        execution_ticket=ticket,
        message="Signal accepted and executed",
    )


@router.post(
    "/train-model",
    response_model=TrainModelResponse,
    dependencies=[Depends(require_api_key)],
)
def train_model(payload: TrainModelRequest) -> TrainModelResponse:
    frame = pd.DataFrame([row.model_dump() for row in payload.rows])
    X = select_feature_matrix(frame)
    y = frame["label"].astype(int)

    try:
        result = train_trade_quality_models(
            X,
            y,
            config=TrainConfig(model_name=payload.model_name, test_size=payload.test_size),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Training failed: {exc}") from exc

    return TrainModelResponse(
        model_name=payload.model_name,
        model_path=result.model_path,
        xgboost_auc=result.xgboost_auc,
        lightgbm_auc=result.lightgbm_auc,
        walk_forward_xgboost_auc_mean=result.walk_forward_xgboost_auc_mean,
        walk_forward_lightgbm_auc_mean=result.walk_forward_lightgbm_auc_mean,
        trained_at=datetime.now(tz=UTC),
    )
