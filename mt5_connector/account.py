from __future__ import annotations

from mt5_connector.connection import MT5Connection


class MT5AccountError(RuntimeError):
    """Raised when account state cannot be read safely."""


def get_balance(connection: MT5Connection) -> float:
    account_info = connection.call("account_info")
    if account_info is None:
        raise MT5AccountError("Unable to load MT5 account info")

    trade_allowed = bool(getattr(account_info, "trade_allowed", True))
    if not trade_allowed:
        raise MT5AccountError("Trading is disabled on this account")

    balance = float(getattr(account_info, "balance", 0.0))
    if balance <= 0.0:
        raise MT5AccountError(f"Account balance is non-positive: {balance}")
    return balance
