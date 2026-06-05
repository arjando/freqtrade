# AI Crypto Scanner Bridge

This folder connects the local `ai-crypto-setup-scanner` project to this
Freqtrade checkout for dry-run testing.

The scanner remains the decision engine. Freqtrade only executes dry-run paper
orders from the exported signal file.

## Signal Source

The scanner writes the stable handoff file here:

```text
C:\Users\arjan\OneDrive\Documenten\ASETUP\trading-scanner-project-complete\freqtrade_bridge\outgoing\execution_signals.jsonl
```

Refresh it from the scanner dashboard with **Export Freq**, or from PowerShell:

```powershell
Set-Location 'C:\Users\arjan\OneDrive\Documenten\ASETUP\trading-scanner-project-complete'
$env:PYTHONPATH='src'
python -m trading_scanner.freqtrade_bridge --latest
```

## Start Dry-Run

From this Freqtrade checkout:

```powershell
.\scripts\start_ai_crypto_dryrun.ps1
```

The script sets `AI_CRYPTO_SIGNALS_PATH` and starts:

```powershell
python -m freqtrade trade --config .\ai_crypto_bridge\ai_crypto_dryrun.example.json --strategy-path .\ai_crypto_bridge\strategies --strategy AiCryptoExternalSignalStrategy
```

## Start Kraken RemotePairList Dry-Run

Use this when the scanner dashboard is running on `http://127.0.0.1:8765`.
Freqtrade will read the Kraken Futures pairlist from:

```text
http://127.0.0.1:8765/freqtrade/pairlist?exchange=kraken&max=15
```

Start it from this Freqtrade checkout:

```powershell
.\scripts\start_ai_crypto_kraken_remote_pairlist.ps1
```

This uses:

```text
ai_crypto_bridge\ai_crypto_kraken_remote_pairlist.dryrun.json
```

It runs on a separate local UI/API port:

```text
http://127.0.0.1:8081
```

Kraken Futures pairs are USD-settled, so this config uses pairs like
`BTC/USD:USD` and stake currency `USD`.

## Web UI

The dry-run config starts the local Freqtrade UI/API at:

```text
http://127.0.0.1:8080
```

Local login:

```text
Username: arjan
Password: ai_crypto_dryrun
```

If the browser shows `Freqtrade UI not installed`, run this once and restart the
bot:

```powershell
.\.venv\Scripts\python.exe -m freqtrade install-ui
```

## Safety

- The config has `"dry_run": true`.
- Do not add real exchange keys in this phase.
- Current scanner exports are `dry_run_replay`; live/current `signal_status = new`
  is the next bridge phase.
- This checkout currently has no built-in BloFin exchange implementation. The
  example config uses Bybit futures as an execution simulator. Real BloFin
  execution needs separate exchange support or a custom executor.
