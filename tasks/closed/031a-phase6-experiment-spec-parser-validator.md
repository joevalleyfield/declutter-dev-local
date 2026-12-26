# Task: Phase 6a - Experiment Spec Parser and Validator

## Summary
Move experiment spec parsing/validation out of shell into Python with explicit schema checks.

## Description
Implement Python parser/validator for `docs/experiments/*.exp` specs, preserving v1 contract expectations and error semantics.

## Execution Snapshot (2026-04-04)
- Added Python parser/validator module: `src/declutter_dev_local/experiment_spec.py`
- Supports:
  - scalar field parsing
  - inline list fields (`commands: echo hi`)
  - block list fields (`commands:\n  - echo hi`)
- Validation errors mirror contract pattern:
  - `error=invalid_experiment_spec:missing_<field>`
- Added unit tests in `tests/test_experiment_spec.py`.
- Known compatibility gaps:
  - parser currently ignores unknown keys (same effective behavior as shell);
  - no quoting/escape normalization beyond raw field extraction (matches current shell contract posture).

## Acceptance Criteria
- [x] Adds Python module for parsing scalar and list fields from `.exp`.
- [x] Validates required fields (`name`, `version`, `category`, `description`, `commands`).
- [x] Provides stable validation errors for missing required fields.
- [x] Includes unit tests for inline vs block list fields and invalid specs.
- [x] Documents known compatibility gaps (if any) versus shell parser.

## Related
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `docs/contracts/experiment-runner-contract-v1.md`
