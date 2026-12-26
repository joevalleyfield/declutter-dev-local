# Task: Post-v1 - Policy Defaults vs Project Overrides Contract

## Summary
Define contract boundaries between global policy defaults and per-project override behavior.

## Description
Specify where defaults live, how projects override them, and how conflict resolution works.

## Execution Snapshot (2026-04-04)
- Contract recorded: `docs/contracts/policy-defaults-overrides-contract-v1.md`

## Acceptance Criteria
- [x] Defines source-of-truth precedence (global, workspace, project, CLI flags).
- [x] Defines schema for override representation and validation.
- [x] Defines conflict resolution and observability behavior.
- [x] Defines migration and backward compatibility expectations.

## Related
- `docs/roadmap.md` (Open Questions)
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
