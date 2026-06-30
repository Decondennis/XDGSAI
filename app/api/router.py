from __future__ import annotations

from fastapi import APIRouter

from app.api.ai_model_versions import router as ai_model_versions_router
from app.api.backend import router as backend_router
from app.api.candles import router as candles_router
from app.api.health import router as health_router
from app.api.trade_features import router as trade_features_router
from app.api.trades import router as trades_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(backend_router)
api_router.include_router(candles_router)
api_router.include_router(trades_router)
api_router.include_router(trade_features_router)
api_router.include_router(ai_model_versions_router)
