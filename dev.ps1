# Local dev launcher — starts Postgres + Redis (Docker) and opens the backend
# and frontend dev servers in their own windows so they run simultaneously.
#
#   Usage:  ./dev.ps1
#   Stop:   close the two spawned windows (Ctrl+C in each), then optionally
#           `docker compose stop postgres redis`.

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "==> Starting Postgres + Redis (Docker)..." -ForegroundColor Cyan
docker compose up -d postgres redis

Write-Host "==> Launching backend  -> http://localhost:8000  (docs: /docs)" -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
  "-NoExit", "-Command",
  "cd `"$root\backend`"; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8000"
)

Write-Host "==> Launching frontend -> http://localhost:3000" -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
  "-NoExit", "-Command",
  "cd `"$root\frontend`"; npm run dev"
)

Write-Host ""
Write-Host "Both servers are starting in separate windows." -ForegroundColor Green
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "  Backend:  http://localhost:8000/docs" -ForegroundColor Green
