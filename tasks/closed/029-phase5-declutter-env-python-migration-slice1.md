# Task: Phase 5 - `declutter-env.sh` Python Migration Slice 1

## Summary
Move `declutter-env.sh` value computation from shell to Python while preserving shell-compatible command outputs.

## Description
Implement first high-leverage migration slice by shifting deterministic env/path and export planning logic into Python. Keep `scripts/declutter-env.sh` as a compatibility wrapper that prints/evals the same contract output.

## Acceptance Criteria
- [ ] Adds Python module/CLI path that computes env exports for `python`, `python-all`, `node`, `rust`, `tmp`, and `all`.
- [ ] `declutter-env.sh exports` delegates value computation to Python (no shell business-logic recomputation).
- [ ] `declutter-env.sh activate` delegates value computation to Python and preserves eval-safe output.
- [ ] Existing parity tests continue to pass; new regression tests pin wrapper-delegation behavior.
- [ ] Migration notes document which logic remains in shell after slice 1 and why.

## Out of Scope
- Shell-hook install flow redesign.
- Full `declutter-env.sh` retirement.
- Policy default changes.

## Related
- `tasks/closed/024-postv1-shell-deprecation-strategy.md`
- `tasks/closed/025-postv1-shell-integration-model-decision.md`
- `docs/plan/shell-surface-inventory-2026-04-04.md`
- `tests/test_env_exports_parity.py`
- `tests/test_env_audit_parity.py`
