$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$scannerRoot = "C:\Users\arjan\OneDrive\Documenten\ASETUP\trading-scanner-project-complete"
$signalsPath = Join-Path $scannerRoot "freqtrade_bridge\outgoing\execution_signals.jsonl"
$freqtradePython = Join-Path $repoRoot ".venv\Scripts\python.exe"
$krakenRunDir = Join-Path $scannerRoot "results\kraken_live_scan"

if (!(Test-Path $freqtradePython)) {
    throw "Freqtrade virtualenv not found at $freqtradePython. Create it with: python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ."
}

if (!(Test-Path $krakenRunDir)) {
    throw "Kraken scanner run not found at $krakenRunDir. Start the Kraken scanner from the dashboard first."
}

Set-Location $scannerRoot
$env:PYTHONPATH = "src"
python -m trading_scanner.freqtrade_bridge --run-dir $krakenRunDir

Set-Location $repoRoot
$env:AI_CRYPTO_SIGNALS_PATH = $signalsPath
$env:AI_CRYPTO_KRAKEN_FUTURES_PAIR_MAP = "1"
& $freqtradePython -m freqtrade trade --config ".\ai_crypto_bridge\ai_crypto_kraken_remote_pairlist.dryrun.json" --strategy-path ".\ai_crypto_bridge\strategies" --strategy AiCryptoExternalSignalStrategy
