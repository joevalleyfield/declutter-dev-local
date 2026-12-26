# Task: Post-v1 - Boundary Confidence Thresholds and UX

## Summary
Define confidence thresholds and prompting UX for automatic vs explicit boundary acceptance.

## Description
Formalize threshold policy and interaction flow for boundary detection confidence to balance safety and ergonomics.

## Execution Snapshot (2026-04-04)
- Contract recorded: `docs/contracts/boundary-confidence-contract-v1.md`
- Mode preview output now includes:
  - `confidence_band`
  - `boundary_action`
  - `requires_confirmation`
  - `boundary_message`
- Threshold edge coverage added in tests.

## Acceptance Criteria
- [x] Defines confidence bands and corresponding UX actions.
- [x] Defines prompt/confirmation behavior for low-confidence boundary detection.
- [x] Defines telemetry/log fields for boundary confidence decisions.
- [x] Defines test cases for threshold edge behavior.

## Related
- `docs/roadmap.md` (Open Questions)
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/022-mode-command-contract-v1.md`
