# PMA Implementation Phase Plan

**Status:** Proposed execution plan  
**Planning baseline:** 2026-12-13  
**Repository:** `simplepeace01/pma-monorepo`

## 1. Implementation approach

Build PMA in small, verifiable slices. Each milestone should produce a working, testable result before the next begins. Do not attempt to implement the entire architecture in one pass.

The current repository is an architectural scaffold. It contains no functioning API, Telegram bot, browser extension, WebMCP client, platform publisher, or skill runtime. Existing working PMA v0.2 code must be inspected and mapped before anything is migrated or rewritten.

### Working rules

- Inspect the relevant existing files before changing them.
- Preserve working behavior unless a change is agreed and justified.
- Implement one milestone at a time; stop for review and validation at each gate.
- Keep the local Windows deployment as the primary target.
- Keep cloud browser/deployment as a supported future extension point, not a first-release requirement.
- Keep publishing approval-first by default.
- Never claim a feature is implemented merely because a folder, interface, or configuration entry exists.
- Add tests alongside behavior, not as a later cleanup task.
- Keep secrets out of source control and skill files.

## 2. Milestones

### Milestone 0 — Repository and legacy implementation audit

**Goal:** Establish what already exists and avoid duplicating or breaking it.

Tasks:
1. Inspect the current monorepo scaffold and record its baseline.
2. Locate and inspect the existing PMA v0.2 repository/files supplied by the user.
3. Map each existing component to the new monorepo structure.
4. Identify duplicate responsibilities, missing dependencies, and migration risks.
5. Agree on the migration map before moving or rewriting code.

Deliverables:
- Existing-to-new path mapping.
- Dependency and runtime inventory.
- Preservation/migration notes.
- A short list of implementation decisions requiring user approval.

**Exit gate:** No code migration begins until the user reviews the mapping.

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
1. Confirm the existing FastAPI/backend code and preserve its working AI provider adapters.
2. Define versioned request/response contracts for API, Telegram, and browser extension communication.
3. Establish configuration loading and environment-variable validation.
4. Add health/status endpoints and structured logging.
5. Establish database access/migrations only after reviewing the existing SQLite implementation.
6. Add unit and integration test conventions.

Deliverables:
- Runnable local API.
- Documented API contracts.
- Configuration validation.
- Health checks and tests.

**Exit gate:** API starts on Windows using documented steps and passes its tests without requiring publishing credentials.

### Milestone 3 — Telegram continuity and first end-to-end workflow

**Goal:** Restore or migrate the existing Telegram interface and idea-to-content workflow.

Tasks:
1. Audit and migrate the existing Telegram bot.
2. Connect it to the API through the agreed contract.
3. Preserve AI provider routing/failover behavior.
4. Reconnect the n8n idea-to-content workflow where appropriate.
5. Add request IDs, error reporting, and traceable workflow status.

Deliverables:
- Telegram can submit an idea and receive generated content.
- Existing provider configuration remains functional.
- Workflow behavior is covered by tests.

**Exit gate:** Demonstrate the complete idea-to-content flow locally before adding browser publishing.

### Milestone 4 — Browser bridge and Chrome extension foundation

**Goal:** Establish a secure local communication path between PMA and a manually authenticated Chrome session.

Tasks:
1. Define the browser-provider interface.
2. Implement the local Chrome connection approach and threat model.
3. Create the minimal Manifest V3 extension shell.
4. Add extension/backend authentication and strict message validation.
5. Detect supported platform tabs without reading or exporting credentials.
6. Add explicit connection status and diagnostic logging.

Deliverables:
- Extension can connect to the local PMA backend.
- PMA can identify a supported tab and report connection state.
- No publishing action is implemented in this milestone.

**Exit gate:** Local connection works reliably and rejects unauthorized origins/messages.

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
Audit legacy code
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

The first coding round should be limited to:
- Milestone 0 audit, then
- Milestone 1 skills foundation.

Do not begin the API migration, Telegram migration, extension, WebMCP, or platform publishing in the same round. The audit may reveal that a different order is safer; if so, update this plan before implementation.

## 5. Definition of done for every milestone

A milestone is complete only when:
- Its scope is implemented and documented.
- Automated tests pass.
- Manual verification steps are recorded.
- Known limitations are explicit.
- No unrelated component was silently rewritten.
- The user has reviewed the deliverable and agreed to proceed.

## 6. Immediate next action

Begin Milestone 0 by obtaining or inspecting the existing PMA v0.2 source tree. Produce the migration map and ask for review. Do not start moving code until that review is complete.
