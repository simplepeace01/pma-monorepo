# Repository Audit and Migration Baseline

**Audit date:** 2026-12-13  
**Repository:** `simplepeace01/pma-monorepo`  
**Monorepo revision audited:** `aedc07881d73f8522956559057eb302a69cd05e8`  
**Legacy source:** User-supplied `pma.zip`  
**Legacy archive SHA-256:** `901c2ca11764c674c2bbbca2dc151591820e062376348b96a4432a660e08e0ea`  
**Status:** Both source trees inspected; migration map prepared for user review. No application code migrated.

## 1. Executive finding

The monorepo is an architectural scaffold, not yet a runnable PMA application. The uploaded legacy archive contains a working-shaped Python/FastAPI API, Telegram bot, AI provider routing, SQLite persistence, Docker Compose setup, PowerShell launch scripts, and an n8n workflow definition.

The archive is materially more complete than the monorepo. It is a credible foundation for migration, but several details need deliberate handling: the API reports version 0.3.0 while the README labels the project v0.2; the SQLite file contains existing records; the workflow is inactive in its JSON export; and Docker/native modes have different request paths.

Both Python source files passed Python AST syntax parsing. This was a static syntax check only; no runtime or integration tests were executed.

## 2. Current monorepo inventory

The monorepo contains:
- The application and package directory scaffold.
- `config/pma.yaml`, which declares default skills behavior.
- Skills authoring documentation and a template.
- Architecture, decision, and implementation planning documents.

It does not yet contain executable API, Telegram, browser extension, AI provider, database, n8n, publishing, or skills-runtime implementation. The skills configuration is declarative and is not loaded by a runtime yet.

## 3. Legacy archive inventory

The archive contains 21 files (plus one empty directory entry), approximately 79 KB uncompressed:

| Legacy path | Contents / role |
|---|---|
| `.env.example` | Environment-variable template; no populated secrets observed |
| `.gitignore` | Excludes environment, virtualenv, bytecode, local data, and SQLite files |
| `api/app/main.py` | FastAPI API, provider configuration/router, prompt, response parsing, SQLite persistence |
| `api/requirements.txt` | API dependencies |
| `api/Dockerfile` | API container image |
| `bot/bot.py` | Telegram bot, allowlist, API/n8n request, content formatting |
| `bot/requirements.txt` | Telegram bot dependencies |
| `bot/Dockerfile` | Bot container image |
| `data/pma.sqlite3` | Existing SQLite database |
| `docker-compose.yml` | API, n8n, bot services and persistent volumes |
| `n8n/workflows/pma-idea-to-content.json` | Webhook → API → response workflow |
| `run-api.ps1`, `run-bot.ps1` | Native Windows startup scripts |
| `requirements.txt` | Combined root dependency file |
| `README.md` | Native Windows and Docker setup, commands, AI router notes |
| `docs/AI-ROUTER.md` | Provider routing behavior |
| `docs/NATIVE-WINDOWS.md` | Native Windows instructions |
| `docs/SECURITY.md` | Security baseline |
| `LICENSE` | Legacy MIT license file |
| `api/app/__pycache__/*.pyc` | Generated Python bytecode; not source |

The ZIP includes a SQLite database with two application tables, `ideas` and `content_assets`, and one row in each. Record contents and user identifiers are intentionally not reproduced in this audit. The database must be treated as user data and must not be committed to the public repository.

The ZIP also includes Python bytecode for CPython 3.12 and 3.13. These generated files are not migration source and should be excluded.

## 4. Legacy runtime and dependency inventory

### API

- FastAPI application: `PMA Content API`.
- API version returned by the application: `0.3.0`.
- Routes observed: `GET /health` and `POST /generate`.
- Request fields: `idea` (8–6000 chars), `source` (default `telegram`), and `user_id` (default empty).
- Persistence: SQLite tables `ideas` and `content_assets`.
- Configurable generation timeout: `GENERATION_TIMEOUT_SECONDS`, default 45 seconds.
- Dependencies: FastAPI 0.115+, Uvicorn 0.30+, HTTPX 0.27+, Pydantic 2.8+ within the stated major-version bounds.

### AI routing

The source supports five provider adapters: Gemini, Groq, OpenRouter, OpenAI, and Perplexity. Provider order is controlled by `AI_PROVIDER_ORDER`. It supports multiple keys per provider, rotates keys, tries another key after 401/403, and applies cooldowns for 429, 5xx, and network failures.

The archive's `.env.example` lists Gemini, Groq, and OpenRouter only. OpenAI and Perplexity are supported in code but are not exposed in that template. The router reacts to provider errors; it does not pre-read quota balances. Preserve this behavior and test it before any refactor.

### Telegram

- Dependency: `python-telegram-bot >=21,<23`; HTTPX.
- Commands: `/start`, `/help`, `/idea`; ordinary text is also treated as an idea.
- Access control: numeric Telegram user allowlist via `ALLOWED_TELEGRAM_USER_IDS`.
- Generation target is selected by `PMA_MODE`: n8n webhook or direct API.
- Bot request timeout defaults to 90 seconds.
- It returns drafts for X, Facebook, and TikTok; it does not publish.

### Persistence

The database schema has:
- `ideas(id, raw_input, source, user_id, created_at)`
- `content_assets(id, idea_id, platform, content_json, provider, model, created_at)`

There are no declared foreign-key constraints or migration scripts in the archive. Preserve the existing database file and schema during migration. Add schema migrations only after confirming compatibility and a safe backup/restore path.

### Workflow and deployment

- n8n workflow: webhook path `pma-idea`, HTTP POST to `http://pma-api:8000/generate`, then JSON response.
- The exported workflow is marked `active: false`; it must be imported and activated in n8n for webhook mode.
- Docker Compose defines API, n8n, and bot services with persistent volumes. n8n's editor is bound to localhost.
- Docker bot mode is configured to call n8n.
- Native Windows `run-bot.ps1` explicitly selects direct API mode; n8n is optional in native mode.
- API Docker image uses Python 3.12; native setup documentation says Python 3.11+.
- n8n image uses the mutable `latest` tag.

## 5. Version and behavior discrepancies to resolve

1. **Version label:** legacy README says PMA v0.2, but the API code and health response report `0.3.0`. Confirm the intended release/version label before carrying it into the monorepo.
2. **Provider list:** implementation supports five providers; the sample environment documents only three. Decide whether OpenAI and Perplexity should remain enabled/configurable in the migrated baseline.
3. **Two execution modes:** native Windows calls the API directly; Docker mode routes through n8n. Preserve both unless the user explicitly chooses otherwise.
4. **n8n activation:** workflow export is inactive. Import/activation is an operator step, not automatic behavior in the current archive.
5. **Database migration:** the archive includes a populated local SQLite file, but it should not be checked into the monorepo. A user-controlled backup and local data migration procedure is required.
6. **Dependency reproducibility:** requirements use version ranges, not a fully locked dependency set. Do not silently upgrade dependencies while migrating.

## 6. Security and operational observations

Positive controls present in the source:
- `.env` is ignored by Git; only a blank/template `.env.example` is included.
- Telegram access is checked against a numeric allowlist.
- Native API binds to `127.0.0.1`.
- Docker API has no published host port; it is on the internal Compose network.
- n8n editor binds to localhost and uses a required encryption key.
- Error URL diagnostics remove query parameters, and configured provider keys are redacted from response details.
- Bot content is HTML-escaped before Telegram HTML formatting.
- Publishing credentials and auto-publishing are not part of this legacy implementation.

Items to preserve or address in later implementation:
- The API has no application-level authentication. Its current exposure is constrained by the native loopback bind and Docker network design; any future remote/cloud exposure needs an explicit authentication and authorization layer.
- The allowlist is fail-closed when empty, while `/start` reports the caller's Telegram ID to support setup. Keep this behavior deliberate and documented.
- n8n uses `latest`; pin a tested version before production-style deployment.
- Compose startup dependencies do not demonstrate readiness of n8n before the bot begins polling. Add health/readiness handling if needed after reproducing the current behavior.
- The workflow is an external orchestration dependency in Docker mode; native mode bypasses it.
- The SQLite archive contains user data. Do not copy it into Git; create a backup/migration procedure and keep runtime database storage local.
- Do not migrate `__pycache__` or `.pyc` files.

## 7. Proposed migration map

The detailed file-by-file map is in [LEGACY_MIGRATION_MAP.md](LEGACY_MIGRATION_MAP.md). It favors a conservative first landing: preserve the current working boundaries and behavior, then refactor into deeper core/integration packages only after regression tests exist.

## 8. Audit verification performed

- Listed and inspected all archive entries.
- Read the API, bot, workflow, Docker Compose, PowerShell scripts, dependency declarations, environment template, README, and security notes.
- Inspected SQLite table definitions and row counts without reproducing record contents.
- Parsed both Python source files successfully with Python's AST parser.
- Did not install dependencies, start services, call AI providers, connect to Telegram/n8n, or execute the application.
- Did not alter the uploaded archive or migrate any application code.

## 9. Review gate

Please review the migration map and confirm the version/provider/mode choices identified there. After that review, implementation can begin in a small slice with tests and a local Windows verification path. No legacy code has been moved or rewritten as part of this audit.
