# Launch Localized MoneyPrinterTurbo WebUI (Hinglish / Hindi / English — Zero Chinese Defaults)
$ErrorActionPreference = "Stop"
$MptDir = Join-Path $PSScriptRoot "..\third_party\MoneyPrinterTurbo"

if (-not (Test-Path (Join-Path $MptDir "webui\Main.py"))) {
    Write-Error "MoneyPrinterTurbo WebUI not found at $MptDir"
    exit 1
}

Write-Host "[Md Sadique Amin Enterprise] Starting Localized MoneyPrinterTurbo WebUI (http://localhost:8501)..." -ForegroundColor Cyan
Push-Location $MptDir
try {
    python -m streamlit run .\webui\Main.py --browser.gatherUsageStats=False --server.enableCORS=True
} finally {
    Pop-Location
}
