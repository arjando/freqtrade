# Trading Agent Runbook

## Current State

This repository is currently a local Freqtrade checkout. The runtime should use Docker Compose and the `freqtradeorg/freqtrade:stable` image instead of running native Python on Windows.

At the time these notes were created:

- Docker was not available on PATH.
- Python was not available on PATH.
- `user_data` existed, but no config or strategy had been created yet.

## Local Setup

From PowerShell:

```powershell
cd C:\freqtrade\freqtrade
docker compose version
docker compose pull
docker compose run --rm freqtrade create-userdir --userdir user_data
docker compose run --rm freqtrade new-config --config user_data/config.json
```

Recommended config choices for the first pass:

- `dry_run`: `true`
- exchange: `blofin`
- stake currency: `USDT`
- trading mode: futures, if trading USDT perps
- margin mode: isolated
- Telegram: enabled once bot token and chat id are ready

Do not commit real API keys.

## BloFin Validation

After config exists, validate BloFin before strategy work:

```powershell
docker compose run --rm freqtrade list-exchanges --all
docker compose run --rm freqtrade list-pairs --config user_data/config.json --quote USDT
```

If futures pairs are needed, test with explicit futures options:

```powershell
docker compose run --rm freqtrade list-pairs --exchange blofin --trading-mode futures --quote USDT
```

Then test data download on one major pair:

```powershell
docker compose run --rm freqtrade download-data --config user_data/config.json --pairs BTC/USDT:USDT --timeframes 15m 1h --timerange 20240101-
```

If BloFin data is limited or unreliable, test strategy logic on a major exchange data source first, then return to BloFin for dry-run/live validation.

## Backtesting

Run backtests with explicit timeranges:

```powershell
docker compose run --rm freqtrade backtesting --config user_data/config.json --strategy ASetupStrategy --timerange 20230101-20241231
```

Out-of-sample test:

```powershell
docker compose run --rm freqtrade backtesting --config user_data/config.json --strategy ASetupStrategy --timerange 20250101-
```

Use protections in backtests once configured:

```powershell
docker compose run --rm freqtrade backtesting --config user_data/config.json --strategy ASetupStrategy --enable-protections --timerange 20250101-
```

Run lookahead checks before trusting results:

```powershell
docker compose run --rm freqtrade lookahead-analysis --config user_data/config.json --strategy ASetupStrategy --timerange 20250101-
```

## Dry-Run

Start dry-run through Docker Compose:

```powershell
docker compose up -d
docker compose logs -f freqtrade
```

Stop:

```powershell
docker compose down
```

## VPS Plan

Recommended initial VPS:

- Provider: Hetzner Cloud
- Plan: CX33
- Location: Germany
- OS: Ubuntu 24.04 LTS

Security baseline:

- SSH key login only
- Disable SSH password login
- Disable root SSH login
- Firewall enabled
- Expose no public admin dashboards
- Prefer WireGuard for private access
- BloFin API key without withdrawal permission
- BloFin IP whitelist to VPS IP if available
- Backups for config, strategy, database, and logs

