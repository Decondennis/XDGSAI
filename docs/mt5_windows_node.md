# MT5 Windows Node Setup

This document covers the MT5 terminal host that complements Linux VPS deployment.

## Why a Windows Node

`MetaTrader5` Python integration requires MT5 terminal runtime, which is typically Windows-native.

## Host Requirements

- Windows 10/11 or Windows Server
- Installed MetaTrader 5 terminal
- Python 3.12+
- Project code checkout (or packaged execution subset)
- Network reachability to Linux VPS API endpoint

## Setup Steps

1. Install Python dependencies in Windows environment:

```powershell
pip install -r requirements.txt
pip install MetaTrader5
```

2. Configure environment variables (PowerShell profile or service env):
- `API_V1_PREFIX`
- `API_KEY`
- MT5 account credentials as needed by `MT5Connection` (`login`, `password`, `server`, `terminal_path`)

3. Keep MT5 terminal logged in and connected.

4. Run execution process (custom service runner / scheduled task) that consumes signals and calls `mt5_connector` methods:
- `connect()`
- `send_buy()`
- `send_sell()`
- `modify_position()`
- `close_position()`

## Recommended Service Pattern

- Use NSSM or Windows Task Scheduler to keep the execution process alive.
- Configure automatic restart on failure.
- Log order request/response and MT5 retcodes.

## Security

- Allow outbound only to VPS API where possible.
- Store secrets in Windows Credential Manager or secure vault.
- Run host behind VPN/private network.
