# Task: Phase 1 Program - Python Env Parity Migration

## Summary
Coordinate and sequence Phase 1 migration of env/path logic from shell scripts into Python with compatibility guarantees.

## Description
This umbrella task owns Phase 1 integration outcomes from `docs/roadmap.md` and ensures implementation tasks stay aligned with `docs/vision.md` principles.

## Acceptance Criteria
- [x] Defines the Phase 1 command/output contract for `declutterctl env exports`.
- [x] Defines shell compatibility boundaries (`declutter-env.sh` as wrapper vs Python-owned logic).
- [x] Establishes parity test matrix for `python`, `python-all`, `node`, `rust`, `tmp`, `all`.
- [x] Links and sequences dependent tasks under this phase.
- [x] Documents rollout and rollback plan for user-visible changes.

## Priority Sequence
1. Contract definition: `tasks/closed/016-phase1-env-exports-contract-v1.md`
2. Parity harness: `tasks/closed/017-phase1-parity-test-harness-for-env-exports.md`
3. Python implementation: `tasks/closed/018-phase1-python-env-exports-implementation.md`
4. Wrapper integration follow-through: `tasks/closed/009-shell-cli-wrapper.md`

## Implementation Notes
- Keep shell UX stable while moving deterministic logic to Python.
- Treat command output format as a contract; changes require explicit approval.
- Use this task as the coordination root for Phase 1 execution.

## Rollout and Rollback
Rollout:
- Keep `declutter-env.sh` as the compatibility wrapper surface for shell workflows.
- Route deterministic export logic through Python-owned `declutterctl env exports` contract behavior.
- Verify parity via fixture and harness tests before shipping behavior changes.

Rollback:
- Revert to shell-only export emission path by using `declutter-env.sh` compatibility behavior.
- Preserve contract docs and parity fixtures to isolate and diagnose drift before re-enabling Python ownership.

## Related
- `docs/roadmap.md` (Phase 1)
- `docs/vision.md` (decision heuristics)
- `tasks/closed/016-phase1-env-exports-contract-v1.md`
- `tasks/closed/017-phase1-parity-test-harness-for-env-exports.md`
- `tasks/closed/018-phase1-python-env-exports-implementation.md`
- `tasks/closed/009-shell-cli-wrapper.md`
