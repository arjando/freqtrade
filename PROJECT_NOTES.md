# Trading Agent Project Notes

## Goal

Build a mostly autonomous crypto trading system where Freqtrade handles execution and risk, BloFin is the target exchange, Telegram provides monitoring/control, and OpenAI can later assist with scoring, reporting, and context analysis.

The user wants to monitor rather than manually operate trades.

## Chosen Architecture

- Runtime engine: Freqtrade
- Runtime style: Docker Compose with `freqtradeorg/freqtrade:stable`
- Exchange target: BloFin via CCXT
- Monitoring/control: Telegram
- Strategy style: strict pro-style A-setup, not high-frequency noise
- AI role: scoring, reporting, context/risk filtering, and research support
- Deployment target: local proof first, then VPS
- Likely VPS: Hetzner Cloud CX33, Germany, Ubuntu 24.04 LTS

## Key Decisions

- Start with Freqtrade, not OctoBot.
- Start without TradingView/webhooks in v1.
- Use TradingView only as optional visual validation or later signal source.
- Use OpenAI API later for useful analysis, not as an unrestricted live buy/sell brain.
- Use Docker to avoid Windows/Python dependency issues.
- Use `stable`, not the local `develop` checkout, for runtime.
- Prove BloFin through Freqtrade/CCXT before live trading.
- The user has access to a very fast custom optimizer from an earlier project. This can be used as a research accelerator once the first Freqtrade strategy/backtest loop exists.

## BloFin Context

The user has previously traded through BloFin using a webhook/API setup for about half a year nonstop without errors. This reduces concerns about BloFin API/account reliability, but Freqtrade/CCXT behavior still needs to be validated separately.

Important validation items:

- Pair format, likely `BTC/USDT:USDT` for USDT perps
- `load_markets`
- `fetch_balance`
- OHLCV data download
- Dry-run behavior
- Micro-live order behavior
- Stoploss/exit behavior before enabling larger live risk

## Risk Principles

- API keys must not have withdrawal permission.
- Use BloFin IP whitelist if available.
- Start in dry-run.
- Start with 1x leverage or no leverage.
- Use small capital for first micro-live.
- Telegram kill switch is required before serious live use.
- Max daily loss, max open trades, cooldowns, and drawdown protections are required.
- Store secrets outside Git and avoid committing `.env` or real config secrets.

## Phases

1. Local proof:
   - Docker works
   - Freqtrade stable image runs
   - Config exists
   - BloFin pairs/data work
   - First strategy backtests

2. Dry-run:
   - Telegram active
   - A-setup strategy running
   - Logs reviewed
   - IS/OOS backtests completed

3. VPS deployment:
   - Hetzner Ubuntu server
   - Docker Compose deployment
   - Firewall, SSH keys, WireGuard optional
   - Monitoring and backups

4. Micro-live:
   - Small balance
   - No withdrawals on API key
   - IP whitelist
   - Conservative risk

5. AI layer:
   - Daily reports
   - Trade quality scoring
   - News/market regime filter
   - Suggested improvements after backtests

6. Research optimizer:
   - Connect the user's custom optimizer to the Freqtrade backtest loop
   - Search only constrained, sensible parameter ranges
   - Optimize on in-sample data only
   - Select robust parameter zones, not just the top historical result
   - Validate on out-of-sample and walk-forward periods before dry-run/live
