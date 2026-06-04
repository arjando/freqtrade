$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$scannerRoot = "C:\Users\arjan\OneDrive\Documenten\ASETUP\trading-scanner-project-complete"
$signalsPath = Join-Path $scannerRoot "freqtrade_bridge\outgoing\execution_signals.jsonl"
$freqtradePython = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (!(Test-Path $freqtradePython)) {
    throw "Freqtrade virtualenv not found at $freqtradePython. Create it with: python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ."
}

Set-Location $scannerRoot
$env:PYTHONPATH = "src"
python -m trading_scanner.freqtrade_bridge --latest

Set-Location $repoRoot
$env:AI_CRYPTO_SIGNALS_PATH = $signalsPath
& $freqtradePython -m freqtrade trade --config ".\ai_crypto_bridge\ai_crypto_dryrun.example.json" --strategy-path ".\ai_crypto_bridge\strategies" --strategy AiCryptoExternalSignalStrategy
