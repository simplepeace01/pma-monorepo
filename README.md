# PMA — Personal Marketing Agent

PMA is a modular, local-first personal marketing agent. This repository is the starting scaffold for a monorepo that will host the API, Telegram interface, browser extension, shared execution components, and supporting infrastructure.

## Current stage

**Stage 1: repository scaffold.** The folders establish boundaries for future components; most are intentionally empty. No platform publishing, browser automation, WebMCP integration, or deployment workflow is implemented yet.

## Architectural direction

- **Local-first:** the initial supported development and operating environment is Windows with a locally running PMA backend.
- **Cloud-capable by design:** interfaces should allow future cloud/browser providers without making cloud deployment a requirement for local use.
- **Modular monorepo:** applications and packages live together but retain clear responsibilities and can be built or deployed independently.
- **Python + TypeScript:** preserve the existing Python/FastAPI direction for the backend; use TypeScript for the Chrome extension and browser-side components.
- **Approval-first publishing:** content publication requires explicit approval by default.
- **Capability-driven execution:** prefer an available official API, then website-provided WebMCP tools, then controlled browser automation, with human handoff when needed.
- **Credentials stay protected:** do not extract or replay browser cookies as a substitute for using the authenticated browser session.

## Repository map

| Path | Responsibility |
|---|---|
| `apps/api` | PMA backend and API |
| `apps/telegram` | Telegram interface |
| `apps/browser-extension` | Chrome extension |
| `core` | Domain logic: intelligence, content, approval, publishing, orchestration |
| `packages` | Reusable contracts and browser/platform execution components |
| `integrations` | AI, Telegram, and publishing integrations |
| `workflows/n8n` | n8n workflow definitions |
| `infrastructure` | Local, Docker, and future cloud deployment assets |
| `database` | Database schema and migrations |
| `prompts` | Versioned prompt assets |
| `tests` | Unit and integration tests |
| `docs` | Architecture, decisions, and development notes |
| `scripts` | Developer and maintenance scripts |

## Development status

See [Architecture notes](docs/architecture/README.md) for the intended boundaries and [Decision log](docs/decisions/README.md) for decisions that should remain visible as the project evolves.

Implementation will proceed in small, reviewable milestones. Empty folders are placeholders, not claims that those components are complete.
