# Task: Phase 2 - Audit Output Contract v1

## Summary
Define the v1 output contract for audit commands as the canonical basis for Python parity and downstream consumers.

## Description
This task formalizes schema and CLI contract for audit outputs (human and JSON) so recommendations/reporting can depend on stable fields.

## Acceptance Criteria
- [x] Defines audit JSON schema v1 and required fields.
- [x] Defines human-readable output contract and exit-code behavior.
- [x] Defines normalization rules for paths and timestamps.
- [x] Defines compatibility expectations with current `declutter-env.sh audit` behavior.
- [x] Documents versioning and backward compatibility policy.

## Implementation Notes
- Schema should be additive-first to minimize breakage.
- Clearly separate informational findings from command failure states.
- Keep contract narrow enough to ship quickly, extensible for Phase 2 follow-ons.

## Testing
- [ ] Adds schema validation tests. (JSON mode deferred; add when JSON output lands)
- [x] Adds fixture-based output contract tests. (Task 020 parity tests added)

## Related
- `docs/roadmap.md` (Phase 2)
- `docs/contracts/audit-output-contract-v1.md`
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- `tasks/closed/001-audit-static-scan.md`
- `tasks/closed/005-audit-dynamic-monitoring.md`
