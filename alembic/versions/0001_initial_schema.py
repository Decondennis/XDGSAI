"""Initial schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-27 00:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ai_model_versions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=50), nullable=False),
        sa.Column("accuracy", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("training_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("parameters", sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("model_name", "version", name="uq_ai_model_versions_model_version"),
    )
    op.create_table(
        "market_candles",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("timeframe", sa.String(length=16), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("high", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("low", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("close", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("volume", sa.Numeric(precision=18, scale=2), nullable=False),
        sa.Column("spread", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("symbol", "timeframe", "timestamp", name="uq_market_candles_symbol_timeframe_timestamp"),
    )
    op.create_index("ix_market_candles_symbol", "market_candles", ["symbol"], unique=False)
    op.create_index("ix_market_candles_timestamp", "market_candles", ["timestamp"], unique=False)
    op.create_table(
        "trades",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("direction", sa.String(length=8), nullable=False),
        sa.Column("entry_price", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("exit_price", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("stop_loss", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("take_profit", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("lot_size", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.Column("profit_loss", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("risk_reward", sa.Numeric(precision=12, scale=4), nullable=True),
        sa.Column("strategy_name", sa.String(length=100), nullable=False),
        sa.Column("ai_confidence", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_trades_created_at", "trades", ["created_at"], unique=False)
    op.create_index("ix_trades_symbol", "trades", ["symbol"], unique=False)
    op.create_table(
        "trade_features",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("trade_id", sa.BigInteger(), nullable=False),
        sa.Column("ema50", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("ema200", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("rsi", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("stochastic_k", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("stochastic_d", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("atr", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("adx", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("market_session", sa.String(length=32), nullable=True),
        sa.ForeignKeyConstraint(["trade_id"], ["trades.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trade_id", name="uq_trade_features_trade_id"),
    )


def downgrade() -> None:
    op.drop_table("trade_features")
    op.drop_index("ix_trades_symbol", table_name="trades")
    op.drop_index("ix_trades_created_at", table_name="trades")
    op.drop_table("trades")
    op.drop_index("ix_market_candles_timestamp", table_name="market_candles")
    op.drop_index("ix_market_candles_symbol", table_name="market_candles")
    op.drop_table("market_candles")
    op.drop_table("ai_model_versions")
