# Task: Phase 1 - Parity Test Harness for Env Exports

## Summary
Build a parity test harness that compares shell and Python export outputs against the v1 contract.

## Description
This task creates contract and regression tests to prevent output drift while Phase 1 logic migrates from shell to Python.

## Acceptance Criteria
- [x] Adds test harness comparing `declutter-env.sh exports` and `declutterctl env exports` outputs.
- [x] Covers profile matrix: `python`, `python-all`, `node`, `rust`, `tmp`, `all`.
- [x] Covers default/no-tech behavior and mixed-tech argument order.
- [x] Captures and asserts error handling behavior.
- [x] Produces actionable diffs when parity fails.

## Implementation Notes
- Prefer snapshot/fixture approach with explicit expected outputs.
- Keep tests stable across environments by normalizing known variable paths where needed.
- Ensure harness is easy to run in CI and locally.

## Testing
- [x] `uv run pytest` includes parity suite.
- [ ] Demonstrate failing diff output on intentional mismatch.

## Related
- `docs/roadmap.md` (Phase 1)
- `tasks/open/011-phase1-python-env-parity-program.md`
- `tasks/closed/016-phase1-env-exports-contract-v1.md`
- `tasks/closed/018-phase1-python-env-exports-implementation.md`
