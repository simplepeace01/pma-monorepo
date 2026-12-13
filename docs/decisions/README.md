# Architecture decision log

Record significant decisions here with date, status, context, and consequences. Keep proposed decisions distinct from implemented behavior.

## Baseline decisions — 2026-12-13

- Repository organization: modular monorepo.
- Primary operating mode: local-first on Windows.
- Future portability: cloud browser/deployment is an intentional extension point, not part of the first implementation milestone.
- Backend direction: Python/FastAPI, preserving existing PMA work.
- Browser client: Chrome Extension using Manifest V3.
- Browser execution: official APIs where suitable; WebMCP when exposed by a site; controlled browser automation as fallback.
- Publishing policy: approval-first by default.
- Initial interface: Telegram.
- Workflow integration: n8n may orchestrate workflows; core domain logic stays independently testable.

These decisions establish direction only. Each implementation milestone should verify assumptions against the actual code and current platform capabilities.
