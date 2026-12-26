# Task: Post-v1 - Mode Persistence Model

## Summary
Define how mode selection persists across sessions and project contexts.

## Description
Decide and contract whether mode is session-only, project-configurable, or both, including explicit UX and storage behavior.

## Execution Snapshot (2026-04-04)
- Contract recorded: `docs/contracts/mode-persistence-contract-v1.md`
- Mode resolution order documented across CLI/session/project/default.

## Acceptance Criteria
- [x] Defines persistence options and user-facing semantics.
- [x] Defines storage location(s) and schema.
- [x] Defines precedence across CLI flag, session state, and persisted config.
- [x] Defines opt-out/reset and auditing behavior.

## Related
- `docs/roadmap.md` (Open Questions)
- `tasks/closed/022-mode-command-contract-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
