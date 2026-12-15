$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!(Test-Path ".env")) { throw "Copy .env.example to .env and configure it first." }
Get-Content ".env" | Where-Object { $_ -match "^[A-Za-z_][A-Za-z0-9_]*=" -and $_ -notmatch "^#" } | ForEach-Object { $p=$_ -split "=",2; [Environment]::SetEnvironmentVariable($p[0],$p[1],"Process") }
$env:PMA_MODE="direct"; $env:PMA_API_URL="http://127.0.0.1:8000"
python apps/telegram/bot.py
