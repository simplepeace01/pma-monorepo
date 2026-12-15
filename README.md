# PMA — Personal Marketing Agent

PMA is a local-first personal marketing agent that turns ideas and product/technology discoveries into social-content drafts for X, Facebook and TikTok.

## Current implementation

The legacy generation workflow is now migrated into the monorepo:
- FastAPI service with /health and /generate.
- Gemini, Groq, OpenRouter, OpenAI and Perplexity provider routing.
- Configurable provider order, multi-key rotation and provider cooldowns.
- SQLite persistence for submitted ideas and generated content bundles.
- Telegram bot with an allowlist and draft-only responses.
- Native Windows mode connecting Telegram directly to the local API.
- Docker Compose mode with n8n as the Telegram-to-API workflow bridge.

The API reports version 0.3.0, carried forward from the legacy implementation.

The Chrome extension supports authenticated local connection and user-triggered, read-only inspection of the active tab, including WebMCP tool discovery where supported. It does not invoke tools, automate page controls, or publish content. Runtime skill selection, browser fallback automation, platform account integrations and social publishing remain unimplemented.

## Architecture direction

- Local-first: Windows is the initial operating environment.
- Cloud-capable by design: future cloud/browser providers should not be required for local use.
- Modular monorepo: applications and reusable packages have separate responsibilities.
- Python + TypeScript: Python/FastAPI backend; TypeScript browser-side components.
- Approval-first publishing: future publishing requires explicit approval by default.
- Capability-driven execution: prefer official APIs, then website-provided WebMCP tools, then controlled browser automation, with human handoff when needed.
- Credentials stay protected: do not extract or replay browser cookies as a substitute for using the authenticated browser session.

## Run locally on Windows (no Docker)

Requirements: Windows 10/11, Python 3.11+, Telegram bot token, and at least one supported AI provider key.

1. From the repository root, copy .env.example to .env.
2. Configure TELEGRAM_BOT_TOKEN, ALLOWED_TELEGRAM_USER_IDS, and one or more provider keys.
3. Create and activate a virtual environment with py -3.12 -m venv .venv and .\.venv\Scripts\Activate.ps1.
4. Install dependencies with python -m pip install -r requirements.txt.
5. In one PowerShell window, run ./scripts/run-api.ps1.
6. In another PowerShell window, run ./scripts/run-bot.ps1.
7. In Telegram, send /start, then send an idea or use /idea followed by your thought.

The native scripts load the root .env file. The API listens on 127.0.0.1:8000; n8n is not required in native mode.

## Docker + n8n

1. Copy .env.example to .env.
2. Configure Telegram and provider credentials, and replace N8N_ENCRYPTION_KEY with a long random secret.
3. Run docker compose up -d --build.
4. Open localhost:5678, create the n8n owner account, then import workflows/n8n/pma-idea-to-content.json.
5. Activate the imported workflow.

The workflow is inactive until imported and activated. The Telegram container uses n8n mode; the API remains private to the Docker network.

## Chrome browser bridge

See [apps/browser-extension/README.md](apps/browser-extension/README.md) for setup. Configure `PMA_BROWSER_BRIDGE_TOKEN` in `.env`, restart the API, then load the unpacked extension from `apps/browser-extension` in `chrome://extensions`. Inspection is user-triggered and read-only.

## Provider configuration

Set AI_PROVIDER_ORDER to the desired fallback order and supply comma-separated keys in the matching provider API_KEYS variable. The example file includes all five supported providers. Model names and compatible base URLs are configurable per provider. The router reacts to actual provider responses; it cannot read quota balances in advance.

## Data and security

- The root .env is ignored by Git. Never commit credentials.
- The Telegram allowlist is fail-closed.
- SQLite data is local and ignored by Git.
- Back up the original database before pointing the migrated app at it.
- The Docker API has no host-published port; the n8n editor binds to localhost.
- No social publishing credentials or automatic publishing are part of the migrated baseline.

## Repository map

| Path | Responsibility |
|---|---|
| apps/api | FastAPI backend |
| apps/telegram | Telegram interface |
| apps/browser-extension | Planned Chrome extension |
| core | Domain logic and orchestration |
| packages | Shared contracts and execution components |
| integrations | AI, Telegram and publishing adapters |
| workflows/n8n | n8n workflow definitions |
| infrastructure | Local, Docker and future cloud assets |
| database | Database schema and migrations |
| skills | User-defined agent skill instructions |
| tests | Automated tests |
| docs | Architecture, decisions and development notes |
| scripts | Developer and maintenance scripts |

See the legacy migration notes, repository audit, and implementation plan in docs/development.
