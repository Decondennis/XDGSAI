from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any
from typing import Protocol


logger = logging.getLogger(__name__)


class MT5ConnectionError(RuntimeError):
    """Raised when MT5 connection operations fail."""


class MT5ClientProtocol(Protocol):
    def initialize(self, **kwargs: Any) -> bool: ...

    def shutdown(self) -> None: ...

    def last_error(self) -> Any: ...

    def terminal_info(self) -> Any: ...


@dataclass(slots=True)
class MT5Connection:
    """Execution-only MT5 connection manager.

    This module only establishes and maintains terminal connectivity.
    It never creates or transforms strategy signals.
    """

    mt5_client: MT5ClientProtocol | None = None
    login: int | None = None
    password: str | None = None
    server: str | None = None
    terminal_path: str | None = None
    timeout_ms: int | None = None
    retry_attempts: int = 3
    retry_delay_seconds: float = 1.0

    def _load_client(self) -> MT5ClientProtocol:
        if self.mt5_client is not None:
            return self.mt5_client

        try:
            import MetaTrader5 as mt5  # type: ignore
        except ImportError as exc:
            raise MT5ConnectionError(
                "MetaTrader5 package is not installed. Install it in a Windows MT5 runtime to use live execution."
            ) from exc

        self.mt5_client = mt5
        return mt5

    def _build_initialize_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {}
        if self.login is not None:
            kwargs["login"] = self.login
        if self.password is not None:
            kwargs["password"] = self.password
        if self.server is not None:
            kwargs["server"] = self.server
        if self.terminal_path is not None:
            kwargs["path"] = self.terminal_path
        if self.timeout_ms is not None:
            kwargs["timeout"] = self.timeout_ms
        return kwargs

    def _is_connected(self, client: MT5ClientProtocol) -> bool:
        try:
            info = client.terminal_info()
        except Exception:
            return False

        if info is None:
            return False

        connected = getattr(info, "connected", None)
        if connected is None:
            return True
        return bool(connected)

    def connect(self, force_reconnect: bool = False) -> MT5ClientProtocol:
        client = self._load_client()

        if not force_reconnect and self._is_connected(client):
            return client

        if force_reconnect:
            self.disconnect()

        initialize_kwargs = self._build_initialize_kwargs()
        for attempt in range(1, self.retry_attempts + 1):
            if client.initialize(**initialize_kwargs):
                logger.info("Connected to MT5 on attempt %s", attempt)
                return client

            logger.warning("MT5 initialize failed on attempt %s: %s", attempt, client.last_error())
            if attempt < self.retry_attempts:
                time.sleep(self.retry_delay_seconds)

        raise MT5ConnectionError(f"Unable to initialize MT5 after {self.retry_attempts} attempts")

    def ensure_connection(self) -> MT5ClientProtocol:
        return self.connect(force_reconnect=False)

    def disconnect(self) -> None:
        client = self.mt5_client
        if client is None:
            return

        try:
            client.shutdown()
            logger.info("Disconnected from MT5")
        except Exception:
            logger.exception("MT5 shutdown failed")

    def call(self, method_name: str, *args: Any, **kwargs: Any) -> Any:
        reconnectable_codes = {-10004, -10005, 10004, 10006}

        for attempt in range(1, self.retry_attempts + 1):
            client = self.ensure_connection()
            method = getattr(client, method_name, None)
            if method is None:
                raise MT5ConnectionError(f"MT5 client does not implement method {method_name}")

            try:
                result = method(*args, **kwargs)
            except Exception as exc:
                logger.warning("MT5 call %s failed on attempt %s: %s", method_name, attempt, exc)
                if attempt >= self.retry_attempts:
                    raise MT5ConnectionError(f"MT5 call {method_name} failed after retries") from exc
                self.connect(force_reconnect=True)
                time.sleep(self.retry_delay_seconds)
                continue

            if result is not None:
                return result

            error = client.last_error()
            code = error[0] if isinstance(error, tuple) and error else None
            logger.warning("MT5 call %s returned None on attempt %s: %s", method_name, attempt, error)

            if code in reconnectable_codes and attempt < self.retry_attempts:
                self.connect(force_reconnect=True)
                time.sleep(self.retry_delay_seconds)
                continue

            raise MT5ConnectionError(f"MT5 call {method_name} failed: {error}")

        raise MT5ConnectionError(f"MT5 call {method_name} failed after {self.retry_attempts} attempts")


def connect(
    connection: MT5Connection | None = None,
    **kwargs: Any,
) -> MT5Connection:
    """Connects to MT5 and returns a ready execution connection."""

    connector = connection or MT5Connection(**kwargs)
    connector.connect(force_reconnect=False)
    return connector
