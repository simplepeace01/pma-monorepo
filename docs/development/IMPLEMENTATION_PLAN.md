# PMA Implementation Phase Plan

**Status:** Proposed execution plan  
**Planning baseline:** 2026-12-13  
**Repository:** `simplepeace01/pma-monorepo`

## 1. Implementation approach

Build PMA in small, verifiable slices. Each milestone should produce a working, testable result before the next begins. Do not attempt to implement the entire architecture in one pass.

The current repository began as an architectural scaffold. The legacy PMA source archive has now been inspected and a migration map prepared. No application code has been moved yet.

### Working rules

- Inspect the relevant existing files before changing them.
- Preserve working behavior unless a change is agreed and justified.
- Implement one milestone at a time; stop for review and validation at each gate.
- Keep the local Windows deployment as the primary target.
- Keep cloud browser/deployment as a supported future extension point, not a first-release requirement.
- Keep publishing approval-first by default.
- Never claim a feature is implemented merely because a folder, interface, or configuration entry exists.
- Add tests alongside behavior, not as a later cleanup task.
- Keep secrets and local user data out of source control and skill files.
- Keep internal planning labels out of PMA application-facing content, interface labels, bot messages, and end-user status text.

## 2. Milestones

### Milestone 0 — Repository and legacy implementation audit

**Goal:** Establish what already exists and avoid duplicating or breaking it.

**Status:** Source inspection and proposed migration mapping complete; awaiting user review.

Deliverables:
- Current monorepo inventory: `docs/development/REPOSITORY_AUDIT.md`.
- File-by-file legacy mapping: `docs/development/LEGACY_MIGRATION_MAP.md`.
- Dependency, runtime, persistence, security, and migration-risk notes.
- User decisions required before migration.

**Exit gate:** User reviews the mapping and confirms the unresolved version, provider, execution-mode, and database decisions. No code migration begins before that review.

### Milestone 1 — Skills foundation and default discovery

**Goal:** Establish the skills convention and make it part of PMA's default request-processing context.

Tasks:
1. Finalize the `skills/<skill-name>/SKILL.md` convention.
2. Implement a safe, recursive skill discovery loader rooted at the configured `./skills` directory.
3. Validate skill metadata and reject malformed or out-of-directory paths.
4. Implement relevant-skill selection when the prompt does not specify skills.
5. Make explicit skill names in a prompt take precedence over automatic selection.
6. Define predictable behavior when no skill matches.
7. Add tests for discovery, selection, explicit override, malformed files, and path traversal.
8. Integrate the loader into the request pipeline only after the existing AI routing/context assembly has been audited.

Initial behavior contract:
- Skills are enabled by default.
- Default directory: `./skills`.
- No explicit skill request: discover available skills and select those relevant to the task.
- Explicit skill request: use the requested skill set rather than automatically selecting unrelated skills.
- No relevant match: continue without a skill.
- Skill instructions cannot override system policy, safety constraints, or user approval requirements.
- Skill scripts are never automatically executed.

Deliverables:
- Tested skill loader and selector.
- Skill authoring documentation and template.
- Runtime integration with a clear on/off configuration.
- Tests demonstrating the default and explicit-selection behavior.

**Exit gate:** A test prompt with no skill name automatically selects a relevant test skill; a prompt naming a skill selects that skill; an unrelated prompt proceeds without one.

### Milestone 2 — Backend foundation and contract baseline

**Goal:** Establish the API and stable internal message contracts without adding platform automation.

Tasks:
1. Migrate the audited API with behavior-preserving tests.
2. Preserve existing FastAPI routes and AI provider routing/failover before refactoring.
3. Define versioned request/response contracts for API, Telegram, and browser extension communication.
4. Establish configuration loading and environment-variable validation.
5. Add health/status endpoints and structured logging.
6. Preserve SQLite compatibility and introduce schema migrations only after a backup/restore test.
7. Add unit and integration test conventions.

Deliverables:
- Runnable local API.
- Documented API contracts.
- Configuration validation.
- Health checks and tests.

**Exit gate:** API starts on Windows using documented steps and passes its tests without requiring publishing credentials.

### Milestone 3 — Telegram continuity and first end-to-end workflow

**Goal:** Restore or migrate the existing Telegram interface and idea-to-content workflow.

Tasks:
1. Migrate the audited Telegram bot without changing commands or allowlist behavior.
2. Connect it to the API through the agreed contract.
3. Preserve direct API and n8n modes unless a reviewed decision changes them.
4. Preserve AI provider routing/failover behavior.
5. Add request IDs, error reporting, and traceable workflow status.

Deliverables:
- Telegram can submit an idea and receive generated content.
- Existing provider configuration remains functional.
- Workflow behavior is covered by tests.

**Exit gate:** Demonstrate the complete idea-to-content flow locally before adding browser publishing.

### Milestone 4 — Browser bridge and Chrome extension foundation

**Status:** Initial local bridge and read-only active-tab inspection implemented; tool invocation and browser fallback remain out of scope.

**Goal:** Establish a secure local communication path between PMA and a manually authenticated Chrome session.

Tasks:
1. Define and document the local browser bridge contract.
2. Implement a Manifest V3 extension with activeTab-only inspection.
3. Add bearer-token authentication and extension-origin CORS restrictions.
4. Detect WebMCP tool metadata in the explicitly selected page without invoking tools.
5. Add explicit connection status and bounded inspection payload validation.

Deliverables:
- Extension can connect to the local PMA backend.
- User can inspect the active tab and receive a WebMCP capability report.
- No publishing action or tool invocation is implemented in this milestone.

**Exit gate:** Local connection works reliably and rejects unauthorized origins/messages. Initial implementation is committed; manual Windows/Chrome verification remains required.

### Milestone 5 — WebMCP discovery and browser fallback

**Goal:** Determine whether a website exposes usable structured tools and provide a controlled fallback.

Tasks:
1. Implement page-context capability detection for WebMCP.
2. Discover and normalize available website-provided tools.
3. Invoke only discovered tools using validated inputs.
4. Implement a small, read-only browser automation fallback for initial testing.
5. Return structured results and explicit capability/error states.
6. Test against a controlled demo page before testing social platforms.

Deliverables:
- WebMCP capability report.
- Tool discovery/invocation contract.
- Browser fallback with bounded actions and tests.

**Exit gate:** Demonstrate detection of both a WebMCP-enabled test page and a page without WebMCP; fallback must not silently pretend that WebMCP exists.

### Milestone 6 — One-platform capability pilot

**Goal:** Validate the execution architecture on one platform before expanding.

Tasks:
1. Select one platform based on accessible account permissions and practical testability.
2. Research its current official API and browser capabilities.
3. Build a capability matrix for the exact operations required.
4. Implement only one low-risk, reversible or draft-only operation first.
5. Record reliability, limitations, human-verification requirements, and failure cases.

Deliverables:
- One platform adapter pilot.
- Evidence-based capability matrix.
- Tests and a decision on whether to expand to another platform.

**Exit gate:** User reviews the pilot and approves the next platform or operation.

### Milestone 7 — Approval workflow and publishing orchestration

**Goal:** Add controlled publication only after the browser and platform pilot are proven.

Tasks:
1. Define draft, review, approval, execution, and result states.
2. Require explicit approval before publication.
3. Bind approval to the exact content, destination, and operation.
4. Prevent stale approvals from authorizing modified content.
5. Record execution results and provide recovery/reconciliation behavior.

Deliverables:
- Auditable approval flow.
- One approved publishing operation.
- Failure and duplicate-prevention tests.

**Exit gate:** No publication occurs without a valid approval for the exact pending action.

### Milestone 8 — Additional platforms and portability

**Goal:** Expand only where capability evidence supports it, then validate deployment portability.

Tasks:
1. Add platforms one at a time using the shared adapter contract.
2. Keep official API, WebMCP, and browser automation capabilities distinct.
3. Add a cloud browser provider behind the same browser-provider interface.
4. Define isolation, session ownership, secret storage, and operator controls for cloud deployments.
5. Document local and cloud deployment profiles separately.

Deliverables:
- Platform-by-platform capability records.
- Optional cloud browser provider.
- Portability tests and deployment documentation.

**Exit gate:** Cloud support is not considered complete until a separate deployment test proves the provider works without changing core workflows.

## 3. Suggested implementation order

```text
Audit legacy code and review migration map
      |
      v
Skills foundation
      |
      v
Backend contracts and API
      |
      v
Telegram + idea-to-content
      |
      v
Browser extension connection
      |
      v
WebMCP discovery + fallback
      |
      v
One-platform capability pilot
      |
      v
Approval workflow + publishing
      |
      v
Additional platforms + cloud provider
```

## 4. Scope boundaries for the first implementation round

The first coding round should be limited to the skills foundation after the audit review gate is satisfied. API and Telegram migration should then be implemented in their own reviewable slices. Do not combine skills runtime, API migration, Telegram migration, extension, WebMCP, and publishing into one implementation pass.

The audit may reveal that a different order is safer; if so, update this plan before implementation.

## 5. Definition of done for every milestone

A milestone is complete only when:
- Its scope is implemented and documented.
- Automated tests pass.
- Manual verification steps are recorded.
- Known limitations are explicit.
- No unrelated component was silently rewritten.
- The user has reviewed the deliverable and agreed to proceed.

## 6. Immediate next action

Ask the user to review `LEGACY_MIGRATION_MAP.md` and confirm the version label, provider scope, execution modes, and database handling. After confirmation, proceed with the next small implementation slice. Do not move legacy code before approval.
