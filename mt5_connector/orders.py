from __future__ import annotations

import logging
from typing import Any

from mt5_connector.connection import MT5Connection


logger = logging.getLogger(__name__)


class MT5OrderError(RuntimeError):
    """Raised when order execution cannot be completed safely."""


def get_price(connection: MT5Connection, symbol: str) -> dict[str, float]:
    normalized_symbol = _normalize_symbol(symbol)
    symbol_selected = connection.call("symbol_select", normalized_symbol, True)
    if not symbol_selected:
        raise MT5OrderError(f"Unable to select symbol {normalized_symbol}")

    tick = connection.call("symbol_info_tick", normalized_symbol)
    bid = float(getattr(tick, "bid", 0.0))
    ask = float(getattr(tick, "ask", 0.0))

    if bid <= 0.0 or ask <= 0.0:
        raise MT5OrderError(f"Invalid market tick for {normalized_symbol}: bid={bid}, ask={ask}")

    return {
        "bid": bid,
        "ask": ask,
        "spread": ask - bid,
    }


def send_buy(
    connection: MT5Connection,
    symbol: str,
    volume: float,
    stop_loss: float,
    take_profit: float,
    deviation: int = 20,
    magic: int = 20260627,
    comment: str = "gsai_buy",
) -> int:
    _validate_volume(volume)
    _validate_deviation(deviation)

    normalized_symbol = _normalize_symbol(symbol)
    price = get_price(connection, normalized_symbol)
    entry = price["ask"]
    _validate_stops("buy", entry, stop_loss, take_profit)

    _ensure_trade_allowed(connection)
    mt5 = connection.ensure_connection()

    request = {
        "action": getattr(mt5, "TRADE_ACTION_DEAL"),
        "symbol": normalized_symbol,
        "volume": float(volume),
        "type": getattr(mt5, "ORDER_TYPE_BUY"),
        "price": entry,
        "sl": float(stop_loss),
        "tp": float(take_profit),
        "deviation": int(deviation),
        "magic": int(magic),
        "comment": comment,
        "type_time": getattr(mt5, "ORDER_TIME_GTC"),
        "type_filling": getattr(mt5, "ORDER_FILLING_IOC"),
    }
    return _send_order(connection, request, side="buy")


def send_sell(
    connection: MT5Connection,
    symbol: str,
    volume: float,
    stop_loss: float,
    take_profit: float,
    deviation: int = 20,
    magic: int = 20260627,
    comment: str = "gsai_sell",
) -> int:
    _validate_volume(volume)
    _validate_deviation(deviation)

    normalized_symbol = _normalize_symbol(symbol)
    price = get_price(connection, normalized_symbol)
    entry = price["bid"]
    _validate_stops("sell", entry, stop_loss, take_profit)

    _ensure_trade_allowed(connection)
    mt5 = connection.ensure_connection()

    request = {
        "action": getattr(mt5, "TRADE_ACTION_DEAL"),
        "symbol": normalized_symbol,
        "volume": float(volume),
        "type": getattr(mt5, "ORDER_TYPE_SELL"),
        "price": entry,
        "sl": float(stop_loss),
        "tp": float(take_profit),
        "deviation": int(deviation),
        "magic": int(magic),
        "comment": comment,
        "type_time": getattr(mt5, "ORDER_TIME_GTC"),
        "type_filling": getattr(mt5, "ORDER_FILLING_IOC"),
    }
    return _send_order(connection, request, side="sell")


def _send_order(connection: MT5Connection, request: dict[str, Any], side: str) -> int:
    mt5 = connection.ensure_connection()
    result = connection.call("order_send", request)

    done = getattr(mt5, "TRADE_RETCODE_DONE", 10009)
    placed = getattr(mt5, "TRADE_RETCODE_PLACED", 10008)
    retcode = getattr(result, "retcode", None)
    if retcode not in {done, placed}:
        raise MT5OrderError(f"MT5 {side} order rejected: retcode={retcode}, result={result}")

    ticket = getattr(result, "order", None) or getattr(result, "deal", None)
    if ticket is None:
        raise MT5OrderError(f"MT5 {side} order succeeded without ticket: {result}")

    logger.info("MT5 %s executed ticket=%s symbol=%s volume=%s", side, ticket, request["symbol"], request["volume"])
    return int(ticket)


def _ensure_trade_allowed(connection: MT5Connection) -> None:
    account_info = connection.call("account_info")
    if account_info is None:
        raise MT5OrderError("Unable to read MT5 account info")

    if not bool(getattr(account_info, "trade_allowed", True)):
        raise MT5OrderError("Trading is disabled on this MT5 account")


def _normalize_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized:
        raise MT5OrderError("Symbol is required")
    return normalized


def _validate_volume(volume: float) -> None:
    if volume <= 0:
        raise MT5OrderError("Volume must be greater than zero")
    if volume > 100:
        raise MT5OrderError("Volume exceeds safety limit of 100 lots")


def _validate_deviation(deviation: int) -> None:
    if deviation < 0 or deviation > 100:
        raise MT5OrderError("Deviation must be between 0 and 100 points")


def _validate_stops(side: str, entry: float, stop_loss: float, take_profit: float) -> None:
    if stop_loss <= 0 or take_profit <= 0:
        raise MT5OrderError("Stop loss and take profit must be positive")

    if side == "buy":
        if stop_loss >= entry:
            raise MT5OrderError("Buy stop loss must be below entry")
        if take_profit <= entry:
            raise MT5OrderError("Buy take profit must be above entry")
        return

    if side == "sell":
        if stop_loss <= entry:
            raise MT5OrderError("Sell stop loss must be above entry")
        if take_profit >= entry:
            raise MT5OrderError("Sell take profit must be below entry")
        return

    raise MT5OrderError(f"Unsupported side {side}")
