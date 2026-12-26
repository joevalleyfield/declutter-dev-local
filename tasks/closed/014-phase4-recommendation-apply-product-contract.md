# Task: Phase 4 Program - Recommendation to Apply Product Contract

## Summary
Define the user-facing contract for recommendation generation and apply flows, including strictness levels and rollback behavior.

## Description
This umbrella task coordinates Phase 4 so recommendations and apply operations behave consistently and safely.

## Acceptance Criteria
- [x] Defines recommendation output contract (human and JSON forms).
- [x] Defines strictness mode semantics (`minimal`, `aggressive`, `zero`).
- [x] Defines mode-command semantics (`declutter mode <name> [path]`) and boundary-confidence output.
- [x] Defines apply safety rails and rollback expectations.
- [x] Links and sequences Phase 4 implementation tasks.
- [x] Defines acceptance tests for end-to-end detection → recommendation → apply.

## Implementation Notes
- Favor explicit behavior over implicit heuristics.
- Preserve user trust with transparent rationale and reversible actions.
- Align command UX with roadmap goals and policy docs.

## Related
- `docs/roadmap.md` (Phase 4)
- `docs/vision.md` (minimal burden, reversibility)
- `docs/contracts/recommendation-apply-contract-v1.md`
- `tasks/closed/009-shell-cli-wrapper.md`
- `tasks/closed/010-recommendations-engine.md`
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/022-mode-command-contract-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
