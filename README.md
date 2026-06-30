# Gold Sentinel AI System

Gold Sentinel AI System (GSAI) is a professional Python foundation for an AI-assisted gold trading platform. This initial scaffold focuses on application structure, configuration, persistence, migration support, testability, and deployment readiness without introducing trading logic yet.

## Architecture Overview

- `app/`: FastAPI runtime boundary and core application code.
- `app/api/`: HTTP routes and API composition.
- `app/core/`: settings, logging, and startup policies.
- `app/database/`: engine, sessions, metadata registration, and migration integration.
- `app/models/`: SQLAlchemy ORM entities for persistent trading data.
- `app/schemas/`: Pydantic contracts for API and service boundaries.
- `app/services/`: application services and orchestration use-cases.
- `app/utils/`: small shared helpers.
- `data_engine/`: future ingestion and normalization pipelines for market data.
- `indicators/`: future technical indicator implementations.
- `strategies/`: future trading strategy definitions and signal generation.
- `backtesting/`: future historical replay and simulation engine.
- `risk_management/`: future capital protection, sizing, and policy controls.
- `ai_engine/`: future model training, inference, and feature engineering.
- `mt5_connector/`: MetaTrader 5 integration boundary for connection, account, orders, and positions.
- `execution/`: execution orchestration workflows.
- `dashboard/`: future operational dashboard or admin interface.
	- React + TypeScript + Tailwind dashboard now lives in this folder.
- `tests/`: unit and integration tests.
- `docs/`: architecture and operational documentation.
- `config/`: deployable configuration assets.

## Included In This Phase

- FastAPI application bootstrap
- Pydantic settings via environment variables
- PostgreSQL-ready SQLAlchemy 2.x setup
- Alembic migration configuration
- ORM models for candles, trades, trade features, and AI model versions
- Docker and Docker Compose setup
- Pytest configuration and starter tests
- Logging configuration

## Market Data Engine

The market data module is implemented in `data_engine/` as a reusable ingestion layer for live collection, backtesting preparation, and AI feature pipelines.

- `data_engine/collector.py`: MT5 historical download orchestration with retries, logging, and database persistence.
- `data_engine/validator.py`: timeframe and symbol validation, duplicate removal, UTC normalization, and missing candle detection.
- `data_engine/processor.py`: candle persistence into PostgreSQL through the existing SQLAlchemy model.

Note: the collector imports the `MetaTrader5` Python package lazily at runtime so the core service and Linux Docker image remain portable. Install `MetaTrader5` in the Windows environment where MT5 is available before using the collector against a terminal.

## Indicator Engine

The technical analysis engine is implemented in `indicators/` using `pandas` and `pandas-ta`.

- `indicators/ema.py`: EMA 50 and EMA 200 overlays.
- `indicators/rsi.py`: RSI 14 oscillator.
- `indicators/macd.py`: MACD line, signal line, and histogram.
- `indicators/stochastic.py`: stochastic oscillator with 14/3/3 settings.
- `indicators/atr.py`: ATR 14 volatility measurement.
- `indicators/adx.py`: ADX 14 plus directional movement lines.
- `indicators/market_structure.py`: higher high, higher low, lower high, and lower low detection.

Example chart generation is documented in `docs/indicator_examples.md`.

## Strategy Engine

The first strategy release is purely rule-based and does not use AI.

- `strategies/base_strategy.py`: reusable strategy interface for single-signal and batch-signal generation.
- `strategies/signal.py`: standardized signal payload containing timestamp, direction, entry, stop loss, take profit, and reason.
- `strategies/gold_strategy.py`: XAUUSD rule-based strategy using EMA trend filter, stochastic cross entries, and ATR-based risk.

The historical fixture used in tests is in `tests/data/xauusd_h1_strategy_sample.csv`.

## Backtesting Engine

The backtesting framework prioritizes simulation accuracy over speed.

- `backtesting/engine.py`: runs strategy signals through trade simulation with spread, slippage, and commission.
- `backtesting/portfolio.py`: tracks trades and account equity progression.
- `backtesting/metrics.py`: computes professional performance metrics.
- `backtesting/report.py`: structured backtest report with export helpers.

Generated report fields include total trades, winners, losers, win rate, profit factor, maximum drawdown, Sharpe ratio, average R multiple, and equity curve.

## Risk Management Engine

The risk module enforces fixed-risk and portfolio-level protections.

- `risk_management/position_sizing.py`: fixed-risk sizing (default 1% per trade) for lot size, position size, and stop distance.
- `risk_management/risk_rules.py`: hard limits for daily loss (2.5%), max drawdown (10%), max open trades (3), and blocked strategy behaviors.
- `risk_management/portfolio_protection.py`: day rollover and real-time trading permission checks.

Blocked modes are enforced by default: martingale, grid, and loss recovery.

## AI Trade Quality Engine

The AI module scores strategy-generated trades and does not predict BUY/SELL direction.

- `ai_engine/features.py`: feature engineering for EMA relationship, RSI, MACD, stochastic, ATR, ADX, market structure, candle patterns, session, spread, and volatility.
- `ai_engine/dataset.py`: label construction (`good` if +1.5R reached, `bad` if stopped out) and model dataset assembly.
- `ai_engine/train.py`: primary XGBoost training and secondary LightGBM comparison with train/test split, regularization, and walk-forward validation.
- `ai_engine/evaluate.py`: model metrics and walk-forward evaluation utilities.
- `ai_engine/model_manager.py`: model persistence and metadata handling.
- `ai_engine/predict.py`: confidence scoring output from 0 to 100.

## MT5 Live Execution

The MT5 connector is execution-only and does not generate strategy signals.

- `mt5_connector/connection.py`: MT5 connect/reconnect lifecycle, retries, and resilient method calls.
- `mt5_connector/account.py`: account safety checks and balance retrieval.
- `mt5_connector/orders.py`: live price reads plus BUY/SELL order execution with risk and parameter validation.
- `mt5_connector/positions.py`: position modification and close logic.

Implemented execution APIs:

- `connect()`
- `get_balance()`
- `get_price()`
- `send_buy()`
- `send_sell()`
- `modify_position()`
- `close_position()`

## API Backend

Phase 9 backend endpoints are available under the API v1 prefix.

- `GET /health`: service liveness.
- `GET /account`: MT5 account balance and connectivity status.
- `GET /trades`: persisted trade list.
- `GET /performance`: aggregate performance metrics.
- `POST /signal`: validated signal intake with optional live execution.
- `POST /train-model`: model training trigger from validated feature rows.

Authentication structure:

- API key header: `X-API-Key`
- `API_AUTH_REQUIRED=false` by default for local development and tests.
- Set `API_AUTH_REQUIRED=true` and configure `API_KEY` in environment for protected access.

Validation and error handling:

- Pydantic request models enforce payload shape and business constraints.
- Structured error responses are returned for validation and internal failures.

API documentation:

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Dashboard (React)

The trading dashboard is implemented in `dashboard/` with React, TypeScript, and Tailwind CSS.

Displayed panels:

- account balance
- open trades
- AI confidence
- win rate
- drawdown
- equity curve
- trade history

Backend integration:

- `GET /api/v1/account`
- `GET /api/v1/trades`
- `GET /api/v1/performance`

Run locally:

```bash
cd dashboard
cp .env.example .env
npm install
npm run dev
```

If API auth is enabled, set `VITE_API_KEY` in `dashboard/.env`.

## Quick Start

1. Create and activate a Python 3.12+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the environment template and adjust values as needed:

```bash
cp .env.example .env
```

4. Start the stack with Docker:

```bash
docker compose up --build
```

5. Run tests:

```bash
pytest
```

## Database Migrations

Create a migration revision after model changes:

```bash
alembic revision --autogenerate -m "describe change"
```

Apply migrations:

```bash
alembic upgrade head
```

## API

Once running, the health endpoint is available at `/api/v1/health`.

## Production Deployment

Production deployment assets for Linux VPS are included:

- `docker-compose.prod.yml`: API, PostgreSQL, dashboard gateway, backups, monitoring.
- `.env.production.example`: production variables template.
- `dashboard/Dockerfile`: React build + Nginx runtime.
- `scripts/backup_postgres.sh`: scheduled PostgreSQL backups.
- `scripts/restore_postgres.sh`: PostgreSQL restore script.
- `scripts/healthcheck_services.sh`: operational health checks.
- `docs/deployment_vps.md`: full Linux VPS runbook.
- `docs/mt5_windows_node.md`: MT5 Windows terminal node preparation.

Quick production startup:

```bash
cp .env.production.example .env.production
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```
