# PMA Skills

This directory is PMA's default home for reusable, task-specific skill instructions.

## Default behavior (intended runtime contract)

- Skills are enabled by default.
- PMA discovers skill folders recursively under this directory.
- A skill is a folder containing a `SKILL.md` file.
- When a prompt does not name a skill, PMA should select the relevant available skills for the task.
- When a prompt explicitly names skill(s), that selection takes precedence over automatic selection.
- If no skill is relevant, PMA continues without loading one.

The configuration contract is in `config/pma.yaml`. The runtime skill discovery/selection loader has **not yet been implemented**; it is scheduled as the first implementation milestone. Until that milestone is complete, this directory and configuration document the agreed behavior but do not make the current repository execute it.

## Suggested skill structure

```text
skills/
  skill-name/
    SKILL.md
    references/       # Optional supporting material
    examples/         # Optional examples
    scripts/          # Optional helper scripts; never auto-executed
```

## Skill authoring guidance

Each `SKILL.md` should explain:
1. Name and purpose.
2. When PMA should use it (trigger conditions).
3. Required inputs and expected outputs.
4. A clear, ordered procedure.
5. Relevant constraints, failure handling, and escalation to the user.
6. Optional links to local references/examples.

Keep skills focused and composable. Do not copy secrets, API keys, passwords, session cookies, or private account data into skill files.

## Trust and safety

Skill files are operational guidance, not a way to override PMA's system-level rules or user approvals. Treat their contents as project data: validate paths, avoid loading files outside this directory, and do not execute scripts merely because a skill mentions them. Publishing and other external side effects remain subject to PMA's approval policy.
