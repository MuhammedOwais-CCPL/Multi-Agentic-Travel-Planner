# Stops the database containers. Close the backend/frontend windows yourself
# (or Ctrl+C in them). Data is kept in Docker volumes between runs.
Set-Location $PSScriptRoot
docker compose stop postgres redis
