# Task: Cross-Phase - Docs and Task Sync Governance

## Summary
Keep roadmap, vision, policy, and task artifacts continuously aligned as implementation evolves.

## Description
This governance task prevents planning drift by enforcing routine updates to roadmap links, task references, and policy cross-links.

## Acceptance Criteria
- [x] Defines update checklist for roadmap/task/policy alignment.
- [x] Defines when tasks must be updated during implementation.
- [x] Defines lightweight review cadence for planning artifact hygiene.
- [x] Adds traceability requirements for new tasks.
- [x] Documents ownership for maintaining planning consistency.

## Implementation Notes
- Keep process lightweight and practical.
- Prefer direct task links over static design prose.
- Treat stale references as debt to fix in-flight.

## Governance Checklist
- On every behavior-changing commit, update the matching task file acceptance/status before or with the code commit.
- When a task is completed, move it from `tasks/open/` to `tasks/closed/` in a dedicated `tasks:` follow-up commit.
- Update `docs/roadmap.md` links whenever task paths/status change.
- Keep contract docs under `docs/contracts/` aligned with command behavior and tests.
- Ensure new task files include explicit `Related` links to roadmap/contract dependencies.

## Update Timing Rules
- Update task acceptance criteria as soon as implementation materially satisfies or invalidates them.
- Do not batch unrelated stale-link fixes indefinitely; include link hygiene in the same PR/stack where drift is introduced.
- Treat task state updates as required exit criteria for each phase slice.

## Review Cadence
- Lightweight hygiene check at each merge-ready point:
  - `tasks/open` reflects only active work.
  - `docs/roadmap.md` points to correct open/closed task locations.
  - Contract documents referenced by active tasks exist and match shipped behavior.

## Ownership
- Primary owner: current implementer for the active change.
- Secondary owner: reviewer verifies task/docs/roadmap consistency before approval.

## Related
- `docs/vision.md`
- `docs/roadmap.md`
- `tasks/README.md`
