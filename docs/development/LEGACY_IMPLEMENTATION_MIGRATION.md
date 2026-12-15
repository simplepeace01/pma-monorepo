# Legacy implementation migration

This import restores the legacy PMA generation service and Telegram workflow into the monorepo layout.

## Preserved behavior
- FastAPI /health and /generate endpoints.
- Gemini, Groq, OpenRouter, OpenAI and Perplexity provider adapters.
- Ordered provider fallback, multiple-key rotation, and cooldowns.
- SQLite idea and content-asset persistence.
- Telegram allowlist and draft-only response.
- Native Windows direct-API mode.
- Docker Compose with n8n webhook mode.

## Data safety and SQLite migration
The legacy SQLite database is deliberately not committed. Keep the original database untouched and make a separate copy into the new repository only after confirming the source path. The migration utility validates SQLite integrity and the required PMA tables, refuses to overwrite an existing destination, verifies the copied file, and leaves the source unchanged.

Example from the repository root:

    python scripts/migrate_legacy_db.py "K:\my-projects\PMA\data\pma.sqlite3" "data\pma.sqlite3"

Use the actual path to your existing database. Do not run this command if the destination already contains data; inspect and back it up first.

## Configuration
The root .env.example lists all five providers. This corrects the stale legacy template; provider implementations and routing behavior remain configurable. Copy it to .env, add credentials locally, and never commit .env.

## Run on Windows without Docker
1. From the repository root, create and activate a virtual environment.
2. Install dependencies with python -m pip install -r requirements.txt.
3. Copy .env.example to .env and configure Telegram and at least one provider.
4. Start ./scripts/run-api.ps1 and ./scripts/run-bot.ps1 in separate PowerShell windows.

## Docker and n8n
Copy .env.example to .env, set a strong N8N_ENCRYPTION_KEY, configure Telegram and provider keys, then run docker compose up -d --build. Import workflows/n8n/pma-idea-to-content.json into n8n and activate it.

The workflow is imported inactive by default. No social account credentials or automatic publishing are introduced.
