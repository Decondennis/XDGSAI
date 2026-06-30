from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from typing import Protocol

from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker

from data_engine.processor import CandleProcessor
from data_engine.validator import CandleRecord
from data_engine.validator import CandleValidationError
from data_engine.validator import find_missing_candles
from data_engine.validator import validate_symbol
from data_engine.validator import validate_timeframe

logger = logging.getLogger(__name__)

MT5_TIMEFRAME_MAP = {
    "M15": "TIMEFRAME_M15",
    "H1": "TIMEFRAME_H1",
    "H4": "TIMEFRAME_H4",
    "D1": "TIMEFRAME_D1",
}


class MT5ClientProtocol(Protocol):
    def initialize(self) -> bool: ...

    def shutdown(self) -> None: ...

    def last_error(self) -> Any: ...

    def copy_rates_range(self, symbol: str, timeframe: Any, start: datetime, end: datetime) -> Any: ...


@dataclass(slots=True)
class CollectionResult:
    symbol: str
    timeframe: str
    candles_downloaded: int
    candles_stored: int
    missing_candles: list[datetime]


class MT5CollectorError(RuntimeError):
    """Raised when MT5 collection cannot be completed."""


class MT5HistoricalDataCollector:
    def __init__(
        self,
        session_factory: sessionmaker[Session] | Callable[[], Session],
        mt5_client: MT5ClientProtocol | None = None,
        retry_attempts: int = 3,
        retry_delay_seconds: float = 1.0,
    ) -> None:
        self.session_factory = session_factory
        self.mt5_client = mt5_client
        self.retry_attempts = retry_attempts
        self.retry_delay_seconds = retry_delay_seconds

    def _load_mt5_client(self) -> MT5ClientProtocol:
        if self.mt5_client is not None:
            return self.mt5_client

        try:
            import MetaTrader5 as mt5  # type: ignore
        except ImportError as exc:
            raise MT5CollectorError(
                "MetaTrader5 package is not installed. Install it in a Windows MT5 runtime to use the collector."
            ) from exc

        self.mt5_client = mt5
        return mt5

    def _connect(self) -> MT5ClientProtocol:
        client = self._load_mt5_client()
        for attempt in range(1, self.retry_attempts + 1):
            if client.initialize():
                logger.info("Connected to MetaTrader 5 on attempt %s", attempt)
                return client

            logger.warning("MT5 initialize failed on attempt %s: %s", attempt, client.last_error())
            if attempt < self.retry_attempts:
                time.sleep(self.retry_delay_seconds)

        raise MT5CollectorError(f"Unable to initialize MetaTrader 5 after {self.retry_attempts} attempts")

    def _copy_rates(self, client: MT5ClientProtocol, symbol: str, timeframe: str, start: datetime, end: datetime) -> Any:
        mt5_timeframe = getattr(client, MT5_TIMEFRAME_MAP[timeframe], None)
        if mt5_timeframe is None:
            raise MT5CollectorError(f"MT5 client is missing timeframe constant for {timeframe}")

        for attempt in range(1, self.retry_attempts + 1):
            rates = client.copy_rates_range(symbol, mt5_timeframe, start, end)
            if rates is not None:
                return rates

            logger.warning(
                "MT5 copy_rates_range failed on attempt %s for %s %s: %s",
                attempt,
                symbol,
                timeframe,
                client.last_error(),
            )
            if attempt < self.retry_attempts:
                time.sleep(self.retry_delay_seconds)

        raise MT5CollectorError(f"Unable to download rates for {symbol} {timeframe}")

    def _transform_rates(self, symbol: str, timeframe: str, rates: Any) -> list[CandleRecord]:
        transformed: list[CandleRecord] = []
        for rate in rates:
            time_value = rate["time"] if isinstance(rate, dict) else rate[0]
            open_value = rate["open"] if isinstance(rate, dict) else rate[1]
            high_value = rate["high"] if isinstance(rate, dict) else rate[2]
            low_value = rate["low"] if isinstance(rate, dict) else rate[3]
            close_value = rate["close"] if isinstance(rate, dict) else rate[4]
            tick_volume = rate.get("tick_volume", 0) if isinstance(rate, dict) else rate[5]
            spread = rate.get("spread") if isinstance(rate, dict) else rate[7]

            transformed.append(
                CandleRecord(
                    symbol=symbol,
                    timeframe=timeframe,
                    timestamp=datetime.fromtimestamp(int(time_value)),
                    open=float(open_value),
                    high=float(high_value),
                    low=float(low_value),
                    close=float(close_value),
                    volume=float(tick_volume),
                    spread=int(spread) if spread is not None else None,
                )
            )
        return transformed

    def collect(self, symbol: str, timeframe: str, start: datetime, end: datetime) -> CollectionResult:
        symbol = validate_symbol(symbol)
        timeframe = validate_timeframe(timeframe)
        client = self._connect()
        try:
            rates = self._copy_rates(client, symbol, timeframe, start, end)
            raw_records = self._transform_rates(symbol, timeframe, rates)
            missing_candles = find_missing_candles(raw_records, timeframe)

            session = self.session_factory()
            try:
                stored_count = CandleProcessor(session).store(raw_records)
            finally:
                session.close()

            logger.info(
                "Collected %s %s candles: downloaded=%s stored=%s missing=%s",
                symbol,
                timeframe,
                len(raw_records),
                stored_count,
                len(missing_candles),
            )
            return CollectionResult(
                symbol=symbol,
                timeframe=timeframe,
                candles_downloaded=len(raw_records),
                candles_stored=stored_count,
                missing_candles=missing_candles,
            )
        except CandleValidationError as exc:
            logger.exception("Candle validation failed for %s %s", symbol, timeframe)
            raise MT5CollectorError(str(exc)) from exc
        except Exception:
            logger.exception("Historical data collection failed for %s %s", symbol, timeframe)
            raise
        finally:
            client.shutdown()
