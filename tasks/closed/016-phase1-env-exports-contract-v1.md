# Task: Phase 1 - Env Exports Contract v1

## Summary
Define the v1 command and output contract for `declutterctl env exports` as the canonical parity target.

## Description
This task establishes the contract baseline required by Phase 1 before implementation and migration work. It specifies invocation patterns, ordering, formatting, and exit behavior.

## Acceptance Criteria
- [x] Defines supported invocation forms and argument precedence.
- [x] Defines canonical output ordering for exports across all tech profiles.
- [x] Defines whitespace/newline behavior and deterministic formatting rules.
- [x] Defines error behavior for unknown technologies and invalid args.
- [x] Defines compatibility constraints relative to existing `declutter-env.sh exports` behavior.
- [x] Documents the contract in a repo-visible reference file.

## Implementation Notes
- Contract decisions must be explicit; avoid implicit "matches current behavior" language.
- Any intentional deviations from shell behavior must be listed with rationale.
- This task is a prerequisite for parity tests and Python implementation tasks.

## Testing
- [ ] Add fixture-based expected outputs for representative inputs. (Task 017)
- [x] Validate deterministic output across repeated runs.

## Related
- `docs/roadmap.md` (Phase 1)
- `docs/contracts/env-exports-contract-v1.md`
- `tasks/open/011-phase1-python-env-parity-program.md`
- `tasks/closed/017-phase1-parity-test-harness-for-env-exports.md`
- `tasks/closed/018-phase1-python-env-exports-implementation.md`
