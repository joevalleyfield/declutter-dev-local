# Task: Post-v1 - Pointer-Only `.declutter` and Centralized Render Artifacts

## Summary
Keep in-repo `.declutter` minimal while moving rendered env artifacts and state outside project roots under `DECLUTTER_BASE`.

## Description
Define and implement a model where repository-local `.declutter` is metadata-only (small pointer/manifest), and generated shell render artifacts live in centralized machine-local state. Shell activation should source pre-rendered artifacts directly in steady state, with regeneration only when invalidation criteria are met.

## Execution Snapshot (2026-04-04)
- Added `declutterctl env render [project] [tech...]` to generate:
  - centralized rendered env:
    - `$DECLUTTER_BASE/workspaces/<slug>/env.sh`
    - `$DECLUTTER_BASE/workspaces/<slug>/env.ps1`
    - `$DECLUTTER_BASE/workspaces/<slug>/env.cmd`
  - centralized metadata: `$DECLUTTER_BASE/workspaces/<slug>/render-metadata.json`
  - single local pointer/config file: `<project>/.declutter/workspace.env`
- Shell hook now prefers source-only steady state:
  - loads `<project>/.declutter/workspace.env`
  - sources centralized rendered env when present
  - cold-start fallback runs `declutter-env.sh render` before fallback activation.
- Audit now enforces `.declutter` guardrails:
  - only `workspace.env` is allowed in repo-local `.declutter/`
  - `workspace.env` must remain under 4096 bytes
  - shell `declutter-env.sh audit` delegates to Python audit path for parity.
- Contract captured: `docs/contracts/workspace-render-artifact-contract-v1.md`

## Acceptance Criteria
- [x] Defines `.declutter` minimal schema for single local pointer/config file.
- [x] Defines centralized artifact layout under `DECLUTTER_BASE` keyed by workspace slug.
- [x] Defines render/invalidation contract (inputs, versioning, stale detection, regeneration trigger).
- [x] Defines shell activation behavior for steady-state source-only path and cold-start fallback.
- [x] Defines audit/policy guardrails that flag in-repo `.declutter` growth beyond allowed limits.
- [x] Documents migration/compatibility behavior for existing workflows.

## Related
- `docs/roadmap.md` (Open Questions)
- `tasks/closed/024-postv1-shell-deprecation-strategy.md`
- `tasks/closed/025-postv1-shell-integration-model-decision.md`
- `tasks/closed/029-phase5-declutter-env-python-migration-slice1.md`
