# Task: Phase 3 Program - Experiment Spec and Runner Contract

## Summary
Define experiment specification and runner behavior contracts to make experiment outcomes reproducible and comparable.

## Description
This umbrella task coordinates Phase 3 hardening of experiment execution, failure handling, and report semantics.

## Acceptance Criteria
- [x] Defines experiment spec contract (fields, parsing rules, validation rules).
- [x] Defines execution semantics (setup/command lifecycle, timing, error handling).
- [x] Defines report and metrics output contracts.
- [x] Links and sequences Phase 3 experiment tasks.
- [x] Documents reproducibility criteria.

## Implementation Notes
- Reduce ad hoc shell parsing/eval risks.
- Standardize failure states and exit behavior.
- Keep experiment outputs suitable for policy evidence.
- Contract doc: `docs/contracts/experiment-runner-contract-v1.md`
- Runner hardening: `scripts/experiment-runner.sh`
- Contract tests: `tests/test_experiment_runner_contract.py`

## Related
- `docs/roadmap.md` (Phase 3)
- `docs/vision.md` (evidence-backed policy principle)
- `tasks/closed/004-experiment-node-pnp-vs-symlink.md`
- `tasks/closed/006-experiment-python-venv-externalized.md`
- `tasks/closed/007-experiment-cross-platform-paths.md`
