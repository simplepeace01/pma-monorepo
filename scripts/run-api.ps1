$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!(Test-Path ".env")) { throw "Copy .env.example to .env and configure it first." }
Get-Content ".env" | Where-Object { $_ -match "^[A-Za-z_][A-Za-z0-9_]*=" -and $_ -notmatch "^#" } | ForEach-Object { $p=$_ -split "=",2; [Environment]::SetEnvironmentVariable($p[0],$p[1],"Process") }
if (!$env:DATABASE_PATH -or $env:DATABASE_PATH -like "/app/*") { $env:DATABASE_PATH="./data/pma.sqlite3" }
python -m uvicorn apps.api.app.main:app --host 127.0.0.1 --port 8000
