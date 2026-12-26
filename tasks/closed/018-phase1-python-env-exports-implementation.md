# Task: Phase 1 - Python Env Exports Implementation

## Summary
Implement `declutterctl env exports` in Python to match the v1 contract and preserve shell compatibility.

## Description
This task delivers the Phase 1 implementation of deterministic env export generation in Python and wires shell wrappers to call Python-owned logic where appropriate.

## Acceptance Criteria
- [x] Adds `declutterctl env exports` command surface.
- [x] Implements tech resolution semantics (`python`, `python-all`, `node`, `rust`, `tmp`, `all`).
- [x] Emits contract-compliant output ordering/format.
- [x] Keeps existing shell UX functional via compatibility wrappers.
- [x] Updates docs for command usage and migration boundaries.

## Implementation Notes
- Reuse planner/path logic from `src/declutter_dev_local/planner.py` where possible.
- Keep side effects out of `exports` command (pure emission only).
- Defer broader `activate` behavior changes unless explicitly included in scope.

## Testing
- [x] Passes parity test harness from task 017.
- [x] Adds focused unit tests for tech resolution and output composition.

## Related
- `docs/roadmap.md` (Phase 1)
- `tasks/open/011-phase1-python-env-parity-program.md`
- `tasks/closed/016-phase1-env-exports-contract-v1.md`
- `tasks/closed/017-phase1-parity-test-harness-for-env-exports.md`
- `tasks/closed/009-shell-cli-wrapper.md`
