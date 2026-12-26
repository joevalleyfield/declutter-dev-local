# Task: Mode CLI - Project-Level Preview Flow

## Summary
Implement `declutter mode <name> [path]` preview flow using boundary heuristics and recommendations.

## Description
Deliver a thin but working mode command that resolves boundary, reports confidence/rationale, and renders recommendation preview without applying changes by default.

## Acceptance Criteria
- [x] Adds `mode` subcommand to `scripts/declutter`.
- [x] Resolves boundary via shared Python resolver (Task 021).
- [x] Validates mode against contract (Task 022).
- [x] Produces preview output including boundary + confidence + recommendation summary.
- [x] Supports JSON output for automation.
- [x] Defaults to preview mode; apply behavior remains gated.
- [x] Adds CLI tests for happy path and unknown/apply-gated mode behavior.

## Implementation Notes
- Integrate with existing classification/audit/recommendation surfaces where available.
- Keep command deterministic and side-effect free in preview mode.
- Defer persistence semantics (session/project config) unless contract explicitly includes them.
- Implementation: `src/declutter_dev_local/mode.py`, `scripts/declutter`
- Recommendation preview source: `src/declutter_dev_local/recommendations.py`
- Wrapper tests: `tests/test_declutter_wrapper.py`

## Related
- `docs/roadmap.md` (Near-term bridge milestone)
- `tasks/closed/009-shell-cli-wrapper.md`
- `tasks/closed/010-recommendations-engine.md`
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/022-mode-command-contract-v1.md`
