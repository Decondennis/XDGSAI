from __future__ import annotations

from dataclasses import dataclass

import pytest

from mt5_connector.account import get_balance
from mt5_connector.connection import MT5Connection
from mt5_connector.connection import MT5ConnectionError
from mt5_connector.connection import connect
from mt5_connector.orders import get_price
from mt5_connector.orders import send_buy
from mt5_connector.positions import close_position
from mt5_connector.positions import modify_position


@dataclass
class FakeTerminalInfo:
    connected: bool


@dataclass
class FakeAccountInfo:
    balance: float = 10000.0
    trade_allowed: bool = True


@dataclass
class FakeTick:
    bid: float
    ask: float


@dataclass
class FakeResult:
    retcode: int
    order: int | None = None
    deal: int | None = None


@dataclass
class FakePosition:
    ticket: int
    symbol: str
    type: int
    volume: float
    price_open: float
    sl: float
    tp: float


class FakeMT5Client:
    ORDER_TYPE_BUY = 0
    ORDER_TYPE_SELL = 1
    TRADE_ACTION_DEAL = 1
    TRADE_ACTION_SLTP = 6
    ORDER_TIME_GTC = 0
    ORDER_FILLING_IOC = 1
    TRADE_RETCODE_DONE = 10009
    TRADE_RETCODE_PLACED = 10008

    def __init__(self, initialize_failures: int = 0) -> None:
        self.initialize_failures = initialize_failures
        self.connected = False
        self.sent_requests: list[dict] = []
        self.positions: dict[int, FakePosition] = {
            77: FakePosition(
                ticket=77,
                symbol="XAUUSD",
                type=self.ORDER_TYPE_BUY,
                volume=0.5,
                price_open=3300.0,
                sl=3290.0,
                tp=3330.0,
            )
        }

    def initialize(self, **kwargs: object) -> bool:
        if self.initialize_failures > 0:
            self.initialize_failures -= 1
            return False
        self.connected = True
        return True

    def shutdown(self) -> None:
        self.connected = False

    def last_error(self) -> tuple[int, str]:
        return (500, "simulated")

    def terminal_info(self) -> FakeTerminalInfo:
        return FakeTerminalInfo(connected=self.connected)

    def account_info(self) -> FakeAccountInfo:
        return FakeAccountInfo()

    def symbol_select(self, symbol: str, enabled: bool) -> bool:
        return enabled and symbol == "XAUUSD"

    def symbol_info_tick(self, symbol: str) -> FakeTick:
        assert symbol == "XAUUSD"
        return FakeTick(bid=3310.0, ask=3310.4)

    def order_send(self, request: dict) -> FakeResult:
        self.sent_requests.append(request)
        return FakeResult(retcode=self.TRADE_RETCODE_DONE, order=12345)

    def positions_get(self, ticket: int) -> list[FakePosition]:
        pos = self.positions.get(ticket)
        return [pos] if pos is not None else []


def test_connect_retries_then_succeeds() -> None:
    connector = connect(connection=MT5Connection(mt5_client=FakeMT5Client(initialize_failures=1), retry_delay_seconds=0))
    assert connector.ensure_connection().terminal_info().connected is True


def test_connect_raises_when_attempts_exhausted() -> None:
    with pytest.raises(MT5ConnectionError):
        connect(connection=MT5Connection(mt5_client=FakeMT5Client(initialize_failures=5), retry_attempts=2, retry_delay_seconds=0))


def test_send_buy_modify_and_close_position() -> None:
    client = FakeMT5Client()
    connection = connect(connection=MT5Connection(mt5_client=client, retry_delay_seconds=0))

    balance = get_balance(connection)
    price = get_price(connection, "XAUUSD")
    ticket = send_buy(
        connection,
        symbol="XAUUSD",
        volume=0.5,
        stop_loss=3305.0,
        take_profit=3320.0,
    )

    assert balance == 10000.0
    assert price["ask"] > price["bid"]
    assert ticket == 12345

    assert modify_position(connection, 77, stop_loss=3295.0, take_profit=3340.0) is True
    assert close_position(connection, 77) is True
    assert len(client.sent_requests) == 3
