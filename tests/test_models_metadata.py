from __future__ import annotations

from app.database.base import Base
from app.models import AIModelVersion
from app.models import MarketCandle
from app.models import Trade
from app.models import TradeFeature


def test_expected_tables_are_registered() -> None:
    assert MarketCandle.__tablename__ in Base.metadata.tables
    assert Trade.__tablename__ in Base.metadata.tables
    assert TradeFeature.__tablename__ in Base.metadata.tables
    assert AIModelVersion.__tablename__ in Base.metadata.tables
