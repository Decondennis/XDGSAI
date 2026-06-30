from __future__ import annotations

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(
    title=settings.app_name,
    debug=settings.app_debug,
    version="0.1.0",
    description="GSAI backend APIs for health, account, trades, performance, signal intake, and model training.",
)
register_exception_handlers(app)
app.include_router(api_router, prefix=settings.api_v1_prefix)
