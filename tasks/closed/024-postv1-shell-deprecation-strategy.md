# Task: Post-v1 - Shell Deprecation Strategy

## Summary
Define timeline, milestones, and guardrails for reducing shell-first internals after v1 stabilization.

## Description
Establish a staged deprecation strategy for shell-heavy internals while preserving compatibility and rollback safety. This task defines the pressure mechanism, not just the analysis.

## Execution Snapshot (2026-04-04)
- Inventory and baseline published: `docs/plan/shell-surface-inventory-2026-04-04.md`.
- Baseline (scripts scope): `2136` shell LOC total, `1734` business-logic LOC, `7` business-logic scripts excluding scenario scripts.
- Highest-leverage migration order:
  1. `declutter-env.sh`
  2. `experiment-runner.sh`
  3. `declutterctl.sh`
  4. `scripts/declutter`

## Checkpoint Schedule
1. Checkpoint 1 (2026-04-10):
   - Owner: repository maintainers.
   - Deliverable: shell inventory finalized and tagged `wrapper|bridge|business-logic`.
   - Gate: Python-first rule enforced for all new user-visible behavior.
2. Checkpoint 2 (2026-04-24):
   - Owner: repository maintainers.
   - Deliverable: first `declutter-env.sh` business-logic slice migrated to Python with parity tests.
   - Gate: no new logic added to `declutter-env.sh` except compatibility plumbing.
3. Checkpoint 3 (2026-05-15):
   - Owner: repository maintainers.
   - Deliverable: Python execution path for experiment spec validation + orchestration.
   - Gate: remaining shell responsibilities explicitly marked compatibility-only.

## Compatibility Window and Communication
- Compatibility window:
  - `declutter-env.sh` direct `exports|activate|apply` remains supported through post-v1 phase checkpoints.
  - Pointer + centralized render activation is preferred path for steady state.
- Communication expectations:
  - Any shell entrypoint behavior change requires release-note entry in task/roadmap update.
  - Shell command removals require at least one checkpoint lead-time notice with replacement command examples.

## Rollback Triggers and Fallback Procedures
- Trigger rollback when:
  - parity/contract tests fail after migration change,
  - activation path cannot source pointer-rendered artifacts reliably,
  - cross-shell startup regressions are observed in zsh/bash/fish/PowerShell/cmd workflows.
- Fallback order:
  1. keep wrapper command stable and route to previous Python-compatible behavior;
  2. use direct eval generation path (`declutter-env.sh activate`) as immediate fallback;
  3. revert only the latest migration slice while preserving contract docs/tests.

## Acceptance Criteria
- [x] Defines shell surface inventory and deprecation candidates.
- [x] Defines phase gates and criteria for deprecating each shell path.
- [x] Defines compatibility window and communication expectations.
- [x] Defines rollback triggers and fallback procedures.
- [x] Declares Python-first rule for all new behavior (shell wrapper-only by default).
- [x] Publishes dated checkpoint schedule (checkpoint 1/2/3) with owners.
- [x] Introduces migration scorecard with baseline and target values.
- [x] Identifies first two concrete migrations with target pull-request scope:
  - `declutter-env.sh` function family migration slice.
  - `experiment-runner.sh` validation/orchestration migration slice.

## Related
- `docs/roadmap.md` (Open Questions)
- `docs/vision.md` (compatibility-preserving migration)
- `tasks/closed/025-postv1-shell-integration-model-decision.md`
