# Task: Mode Command Contract v1

## Summary
Define the user-facing contract for `declutter mode <name> [path]` including outputs, confidence, and safety semantics.

## Description
Establish the mode intent contract before full implementation so recommendation/apply flows remain predictable and testable.

## Acceptance Criteria
- [x] Defines supported mode names in v1 (`minimal`, `aggressive`, `zero`) and alias policy.
- [x] Defines command forms and argument precedence (`mode`, optional path, preview/apply flags).
- [x] Defines human and JSON output schema including:
  - `mode`
  - `boundary_path`
  - `confidence`
  - `rationale`
  - `recommendation_preview`
- [x] Defines safety rails: preview-first default and confirmation requirements for apply.
- [x] Defines error and exit-code behavior for unknown mode and unresolved boundary.

## Implementation Notes
- Keep contract narrow for v1 and additive for future mode expansion.
- Align terminology with existing `apply` strictness semantics.
- Contract doc: `docs/contracts/mode-command-contract-v1.md`

## Related
- `docs/roadmap.md` (Phase 4 + Product Direction)
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
