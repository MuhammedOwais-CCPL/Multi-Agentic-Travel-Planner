# Starts the whole AI Travel Planner stack locally.
#   Postgres + Redis -> Docker containers
#   Backend (FastAPI) -> new window, http://localhost:8000
#   Frontend (Next.js) -> new window, http://localhost:3000
# Requires Docker Desktop to be running.
$root = $PSScriptRoot
Set-Location $root

Write-Host "Starting Postgres + Redis..." -ForegroundColor Cyan
docker compose up -d postgres redis
if (-not $?) { Write-Host "Docker failed - is Docker Desktop running?" -ForegroundColor Red; exit 1 }

Write-Host "Waiting for Postgres..." -ForegroundColor Cyan
for ($i = 0; $i -lt 30; $i++) {
    docker compose exec -T postgres pg_isready -q
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep -Seconds 1
}

Write-Host "Applying DB migrations..." -ForegroundColor Cyan
Push-Location "$root\backend"
poetry run alembic upgrade head
Pop-Location

Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; poetry run uvicorn app.main:app --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"

Write-Host ""
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "Backend:  http://localhost:8000  (API docs: /docs)" -ForegroundColor Green
Write-Host "Close the two server windows (or run .\stop.ps1) to stop."
