from __future__ import annotations

from decimal import Decimal

from sqlalchemy import ForeignKey
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.database.base import Base


class TradeFeature(Base):
    __tablename__ = "trade_features"

    id: Mapped[int] = mapped_column(primary_key=True)
    trade_id: Mapped[int] = mapped_column(ForeignKey("trades.id", ondelete="CASCADE"), unique=True)
    ema50: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    ema200: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    rsi: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    stochastic_k: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    stochastic_d: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    atr: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    adx: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    market_session: Mapped[str | None] = mapped_column(String(32), nullable=True)

    trade = relationship("Trade", back_populates="features")
