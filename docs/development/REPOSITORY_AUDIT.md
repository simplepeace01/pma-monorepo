# Repository Audit and Migration Baseline

**Audit date:** 2026-12-13  
**Repository:** `simplepeace01/pma-monorepo`  
**Audited revision:** `aedc07881d73f8522956559057eb302a69cd05e8`  
**Status:** Current-repository inspection complete; legacy comparison pending source access.

## 1. Executive finding

The repository is an architectural scaffold, not yet a runnable PMA application. The inspected tree contains configuration and planning documentation, directory placeholders, and a skills authoring template. It does not contain executable API, Telegram, browser-extension, AI-provider, database, workflow, or publishing implementation.

No application code was changed during this audit.

## 2. Current repository inventory

| Area | Observed state | Audit conclusion |
|---|---|---|
| `apps/api` | Placeholder only | No runnable API or backend entry point |
| `apps/telegram` | Placeholder only | No bot implementation |
| `apps/browser-extension` | Placeholder only | No Manifest V3 extension |
| `core/*` | Placeholder directories | No domain logic |
| `packages/*` | Placeholder directories | No shared contracts or execution packages |
| `integrations/ai` | Placeholder only | No provider adapters or routing |
| `integrations/telegram` | Placeholder only | No Telegram integration |
| `integrations/publishing` | Placeholder only | No publishing adapters |
| `workflows/n8n` | Placeholder only | No workflow definitions |
| `database` | Placeholder only | No schema or migrations |
| `infrastructure/*` | Placeholder directories | No local, Docker, or cloud deployment implementation |
| `tests/*` | Placeholder directories | No automated test suite |
| `skills/` | README and template | Convention exists; runtime discovery/selection is not implemented |
| `config/pma.yaml` | Declarative defaults | No runtime configuration loader is present |
| `docs/` | Architecture, decisions, plan | Direction is documented, not executable |

The repository README accurately describes the project as a scaffold and explicitly avoids claiming that browser automation, WebMCP, publishing, or deployment are implemented.

## 3. Existing architectural commitments to preserve during migration

The current documentation establishes these constraints:

- Windows local operation is the first target.
- The repository remains a modular monorepo, with independently responsible applications and packages.
- The backend direction is Python/FastAPI.
- Telegram is the initial user interface.
- Existing AI provider routing and failover behavior should be preserved where present in the legacy source.
- n8n may orchestrate workflows, but core business logic should remain independently testable.
- Publishing is approval-first.
- Browser authentication remains user-controlled; browser cookies must not be exported or replayed.
- Official APIs, website-provided WebMCP tools, controlled browser automation, and human handoff remain distinct execution paths.
- Cloud browser/deployment is a future extension point, not a prerequisite for local operation.

These are migration constraints, not proof that the corresponding runtime features currently exist in this repository.

## 4. Legacy PMA v0.2 comparison

**Blocked pending source access.**

Earlier project work identifies a legacy implementation with Python/FastAPI, a Telegram bot, n8n integration, SQLite, Docker Compose/PowerShell launch scripts, and Gemini/Groq/OpenRouter provider configuration. The known historical paths include:

- `api/app/main.py`
- `bot/bot.py`
- `n8n/workflows/pma-idea-to-content.json`
- `docker-compose.yml`
- `requirements.txt`
- `run-api.ps1`
- `run-bot.ps1`
- `.env.example`

These names and prior test observations are useful leads only. The actual source files, dependencies, current working state, and exact provider-routing behavior have not been inspected in this repository audit. They must not be treated as verified current code.

No migration mapping is approved yet. In particular, do not copy files into the monorepo based only on historical path names.

## 5. Provisional migration questions

Once the legacy source is available, inspect and record:

1. Exact file tree and entry points.
2. Python version and dependency versions.
3. API routes, request/response formats, and runtime configuration.
4. AI provider adapters, key selection, routing, retries, and failover.
5. Telegram command/update handling and error behavior.
6. SQLite schema, persistence behavior, and migration requirements.
7. n8n workflow inputs, outputs, credentials, and dependencies.
8. Docker and PowerShell startup behavior on Windows.
9. Existing tests, manual verification steps, and known defects.
10. Environment-variable names only; never copy secret values into the audit or repository.

## 6. Provisional destination map

This is a proposed mapping based on the documented architecture. It must be reconciled with actual legacy files before migration.

| Legacy responsibility | Proposed monorepo destination | Migration rule |
|---|---|---|
| FastAPI application and routes | `apps/api` | Preserve routes and behavior before refactoring |
| AI provider clients and routing | `integrations/ai` and/or `core/intelligence` | Separate provider I/O from routing policy; verify existing boundaries first |
| Telegram bot | `apps/telegram` and `integrations/telegram` | Preserve commands and message behavior |
| n8n workflow JSON | `workflows/n8n` | Preserve workflow semantics and document required credentials |
| SQLite schema/data access | `database` and API persistence module | Preserve data compatibility; do not discard existing data |
| Docker Compose | `infrastructure/docker` or `infrastructure/local` | Keep Windows local startup straightforward |
| PowerShell launch scripts | `scripts` | Preserve usable developer commands |
| Environment template | repository-root `.env.example` or documented config location | Include variable names and safe placeholders only |
| Tests | `tests/unit` and `tests/integration` | Carry forward useful tests and add migration regression tests |

## 7. Required next input

Provide the GitHub URL for the legacy PMA v0.2 repository, or upload its source as a ZIP/archive. If it is a private repository, provide an accessible source archive instead.

After source inspection, complete the file-by-file mapping, dependency inventory, risk register, and preservation plan. Present that mapping for review before moving or rewriting any legacy code.

## 8. User-interface wording constraint

The internal planning label **“Milestone 0”** is reserved for commit messages and planning documents. It must not appear in PMA application-facing content, interface labels, bot messages, logs intended for end users, or runtime status text. Prefer user-facing descriptions of the actual task or outcome instead of exposing internal project sequencing labels.
