from __future__ import annotations

import logging
from typing import Any

from mt5_connector.connection import MT5Connection
from mt5_connector.orders import MT5OrderError
from mt5_connector.orders import get_price


logger = logging.getLogger(__name__)


class MT5PositionError(RuntimeError):
    """Raised when MT5 position management fails."""


def modify_position(
    connection: MT5Connection,
    position_ticket: int,
    stop_loss: float | None = None,
    take_profit: float | None = None,
    comment: str = "gsai_modify",
) -> bool:
    if stop_loss is None and take_profit is None:
        raise MT5PositionError("At least one of stop_loss or take_profit must be provided")

    position = _get_position_by_ticket(connection, position_ticket)
    symbol = str(getattr(position, "symbol", "")).upper()
    if not symbol:
        raise MT5PositionError(f"Position {position_ticket} has no symbol")

    open_price = float(getattr(position, "price_open", 0.0))
    current_sl = float(getattr(position, "sl", 0.0))
    current_tp = float(getattr(position, "tp", 0.0))
    side = _position_side(connection, position)

    new_sl = float(stop_loss) if stop_loss is not None else current_sl
    new_tp = float(take_profit) if take_profit is not None else current_tp
    _validate_sl_tp_for_side(side, open_price, new_sl, new_tp)

    mt5 = connection.ensure_connection()
    request = {
        "action": getattr(mt5, "TRADE_ACTION_SLTP"),
        "position": int(position_ticket),
        "symbol": symbol,
        "sl": new_sl,
        "tp": new_tp,
        "comment": comment,
    }

    result = connection.call("order_send", request)
    retcode = getattr(result, "retcode", None)
    done = getattr(mt5, "TRADE_RETCODE_DONE", 10009)
    placed = getattr(mt5, "TRADE_RETCODE_PLACED", 10008)
    if retcode not in {done, placed}:
        raise MT5PositionError(f"Modify failed for position {position_ticket}: retcode={retcode}, result={result}")

    logger.info("Modified position=%s sl=%s tp=%s", position_ticket, new_sl, new_tp)
    return True


def close_position(
    connection: MT5Connection,
    position_ticket: int,
    deviation: int = 20,
    magic: int = 20260627,
    comment: str = "gsai_close",
) -> bool:
    position = _get_position_by_ticket(connection, position_ticket)
    symbol = str(getattr(position, "symbol", "")).upper()
    if not symbol:
        raise MT5PositionError(f"Position {position_ticket} has no symbol")

    side = _position_side(connection, position)
    volume = float(getattr(position, "volume", 0.0))
    if volume <= 0:
        raise MT5PositionError(f"Position {position_ticket} has invalid volume {volume}")

    price = get_price(connection, symbol)
    mt5 = connection.ensure_connection()
    if side == "buy":
        close_type = getattr(mt5, "ORDER_TYPE_SELL")
        close_price = price["bid"]
    else:
        close_type = getattr(mt5, "ORDER_TYPE_BUY")
        close_price = price["ask"]

    request = {
        "action": getattr(mt5, "TRADE_ACTION_DEAL"),
        "position": int(position_ticket),
        "symbol": symbol,
        "volume": volume,
        "type": close_type,
        "price": close_price,
        "deviation": int(deviation),
        "magic": int(magic),
        "comment": comment,
        "type_time": getattr(mt5, "ORDER_TIME_GTC"),
        "type_filling": getattr(mt5, "ORDER_FILLING_IOC"),
    }

    result = connection.call("order_send", request)
    retcode = getattr(result, "retcode", None)
    done = getattr(mt5, "TRADE_RETCODE_DONE", 10009)
    placed = getattr(mt5, "TRADE_RETCODE_PLACED", 10008)
    if retcode not in {done, placed}:
        raise MT5PositionError(f"Close failed for position {position_ticket}: retcode={retcode}, result={result}")

    logger.info("Closed position=%s symbol=%s side=%s", position_ticket, symbol, side)
    return True


def _get_position_by_ticket(connection: MT5Connection, position_ticket: int) -> Any:
    positions = connection.call("positions_get", ticket=int(position_ticket))
    if not positions:
        raise MT5PositionError(f"Position {position_ticket} not found")
    return positions[0]


def _position_side(connection: MT5Connection, position: Any) -> str:
    mt5 = connection.ensure_connection()
    position_type = getattr(position, "type", None)
    buy_type = getattr(mt5, "ORDER_TYPE_BUY")
    sell_type = getattr(mt5, "ORDER_TYPE_SELL")
    if position_type == buy_type:
        return "buy"
    if position_type == sell_type:
        return "sell"
    raise MT5PositionError(f"Unsupported position type {position_type}")


def _validate_sl_tp_for_side(side: str, entry: float, stop_loss: float, take_profit: float) -> None:
    if stop_loss <= 0 or take_profit <= 0:
        raise MT5PositionError("Stop loss and take profit must be positive")

    try:
        from mt5_connector.orders import _validate_stops  # local import to avoid circular dependency

        _validate_stops(side, entry, stop_loss, take_profit)
    except MT5OrderError as exc:
        raise MT5PositionError(str(exc)) from exc
