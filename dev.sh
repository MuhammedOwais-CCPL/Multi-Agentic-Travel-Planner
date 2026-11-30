#!/usr/bin/env bash
# Local dev launcher (Git Bash / macOS / Linux) — starts Postgres + Redis
# (Docker) and runs the backend and frontend dev servers together. Ctrl+C stops
# both.
#
#   Usage:  ./dev.sh
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Starting Postgres + Redis (Docker)..."
docker compose up -d postgres redis

# Pick the venv python (Windows vs POSIX layout).
if [ -x "$root/backend/.venv/Scripts/python.exe" ]; then
  PY="$root/backend/.venv/Scripts/python.exe"
else
  PY="$root/backend/.venv/bin/python"
fi

echo "==> Launching backend  -> http://localhost:8000  (docs: /docs)"
( cd "$root/backend" && "$PY" -m uvicorn app.main:app --reload --port 8000 ) &
backend_pid=$!

echo "==> Launching frontend -> http://localhost:3000"
( cd "$root/frontend" && npm run dev ) &
frontend_pid=$!

trap 'echo; echo "Stopping..."; kill "$backend_pid" "$frontend_pid" 2>/dev/null || true' INT TERM EXIT
wait
