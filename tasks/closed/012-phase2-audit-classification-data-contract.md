# Task: Phase 2 Program - Audit and Classification Data Contract

## Summary
Define and govern the shared data contracts for audit and classification outputs before broader automation.

## Description
This umbrella task owns Phase 2 integration consistency across static audit, dynamic audit, classification, and cache analysis work.

## Acceptance Criteria
- [x] Defines canonical JSON schemas for audit and classification outputs.
- [x] Defines schema versioning approach and backward-compatibility policy. (audit v1 scope)
- [x] Defines required fields for downstream recommendations and reporting. (audit v1 scope)
- [x] Links and sequences Phase 2 implementation tasks.
- [x] Documents contract test expectations. (human output parity in scope)

## Priority Sequence
1. Audit output contract v1: `tasks/closed/019-phase2-audit-output-contract-v1.md`
2. Python audit parity implementation: `tasks/closed/020-phase2-python-audit-cli-parity.md`
3. Static/dynamic audit and classification expansion:
   - `tasks/closed/001-audit-static-scan.md`
   - `tasks/closed/005-audit-dynamic-monitoring.md`
   - `tasks/closed/002-classification-engine.md`
4. Global cache analysis integration: `tasks/closed/008-global-cache-analysis.md`

## Implementation Notes
- Prioritize contract stability over feature breadth.
- Keep data model pragmatic and additive where possible.
- Ensure outputs are usable by both humans and automation.

## Related
- `docs/roadmap.md` (Phase 2)
- `docs/vision.md` (evidence and reversibility principles)
- `tasks/closed/019-phase2-audit-output-contract-v1.md`
- `tasks/closed/020-phase2-python-audit-cli-parity.md`
- `tasks/closed/001-audit-static-scan.md`
- `tasks/closed/002-classification-engine.md`
- `tasks/closed/005-audit-dynamic-monitoring.md`
- `tasks/closed/008-global-cache-analysis.md`
