# A-Setup Strategy Specification

## Intent

Build a strict, low-frequency A-setup strategy that scans many liquid crypto pairs and only trades when trend, pullback, confirmation, liquidity, and risk/reward align.

The first version should be simple, explainable, and testable. Avoid over-complex AI-driven execution in v1.

## Initial Scope

- Direction: long-only first
- Market: USDT futures/perps, if BloFin validates correctly
- Timeframe: 15m entries
- Informative timeframes: 1h and optionally 4h
- Pair universe: start with 20-60 liquid USDT pairs, not 100 immediately
- Leverage: 1x during early testing
- Max open trades: 1-3
- Expected frequency: around 0-2 trades per day after filters

## Market Regime Filter

Only allow new long trades when broad market context is acceptable.

Possible rules:

- BTC/USDT is above 1h EMA200
- BTC 1h trend is not sharply down
- No extreme recent BTC dump
- Market volatility is not chaotic
- Optional later: news/macro risk filter through OpenAI/reporting layer

## Pair Trend Filter

Candidate pair should show clean bullish structure.

Possible rules:

- 1h close above EMA200
- 1h EMA50 above EMA200
- ADX above a trend threshold, for example 20-25
- Avoid pairs with extremely low volume or high spread

## Entry Setup

The intended setup is trend pullback continuation:

- Pair is in bullish higher-timeframe trend.
- Price pulls back toward EMA20/EMA50 zone.
- RSI resets into a healthy pullback zone, roughly 40-55.
- Momentum confirms recovery.
- Entry is allowed only after a confirmation candle.

Possible confirmation:

- 15m candle closes above EMA20
- Candle closes above prior candle high
- Volume is not abnormally weak
- Price is not directly below obvious resistance

## Risk/Reward

Every trade must have explicit invalidation and target logic.

Long example:

- Entry: confirmation close
- Stop: below recent swing low or ATR-based stop
- Target: prior resistance, measured move, or fixed R multiple
- Minimum R:R: 2.0
- Preferred R:R: 2.5+

Skip trade if:

- Stop is too far away
- Target is too close
- Spread/fees make R:R unattractive
- Setup appears late after a large move

## Exits

Initial candidates:

- Hard stoploss below invalidation
- Take profit around 2R-3R
- Optional trailing stop after 1R or 1.5R
- Exit if trend/momentum fails

Avoid complex dynamic exits until baseline behavior is understood.

## Freqtrade Protections

Required before serious dry-run/live:

- CooldownPeriod
- StoplossGuard
- MaxDrawdown
- LowProfitPairs

Pairlist/filter candidates:

- VolumePairList
- AgeFilter
- SpreadFilter
- PriceFilter
- VolatilityFilter
- RangeStabilityFilter

## Backtest Method

Use IS/OOS by default.

Example split:

- IS: 2023-01-01 through 2024-12-31
- OOS: 2025-01-01 through current date

Rules:

- Tune only on IS.
- Test OOS only after deciding parameters.
- Do not repeatedly tune to OOS.
- Include fees and realistic assumptions.
- Check results per pair and overall portfolio.
- Run lookahead analysis before trusting results.

## Optimization Method

The user has access to a fast custom optimizer that can repeatedly run backtests while changing parameters. Use it only after the baseline strategy is implemented and produces valid backtest results.

Optimization rules:

- Keep the strategy structure fixed during early optimization.
- Optimize only a small set of interpretable parameters at once.
- Use constrained ranges that make trading sense.
- Optimize on IS only.
- Validate untouched on OOS.
- Prefer stable parameter zones over one best result.
- Penalize high drawdown, too few trades, unstable per-pair results, and poor OOS transfer.

Candidate parameter ranges:

- EMA fast: 20-60
- EMA slow: 150-250
- ADX minimum: 15-30
- RSI pullback lower/upper zone: 35-55
- ATR stop multiplier: 1.2-3.0
- Minimum R:R: 1.8-3.5
- Volume threshold: 1.0-2.0x average volume
- Cooldown candles: 2-12

The optimizer should be treated as a research accelerator, not as proof that a strategy has an edge.

## AI Role

OpenAI should initially be used for:

- Daily summaries
- Log analysis
- Trade quality reports
- Suggested strategy improvements
- Optional setup veto/scoring after Freqtrade finds candidates

OpenAI should not initially be used as an unrestricted direct live trade decision maker.
