# Launch Self-Hosted Postiz Social Scheduling & MCP Server (from cloned third_party/postiz-app)
$ErrorActionPreference = "Stop"
$PostizDir = Join-Path $PSScriptRoot "..\third_party\postiz-app"

if (-not (Test-Path (Join-Path $PostizDir "docker-compose.yaml"))) {
    Write-Error "Cloned Postiz repository not found at $PostizDir"
    exit 1
}

Write-Host "[Md Sadique Amin Enterprise] Starting Postiz Self-Hosted Compose Stack (Port 4007)..." -ForegroundColor Cyan
Push-Location $PostizDir
try {
    docker compose up -d
    Write-Host "[OK] Postiz UI & Public API v1 launching at http://localhost:4007" -ForegroundColor Green
    Write-Host "[OK] MCP Server endpoint: http://localhost:4007/mcp/<YOUR_API_KEY>" -ForegroundColor Green
} finally {
    Pop-Location
}
