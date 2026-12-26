# Task: Phase 6d - Experiment Report Rendering Parity

## Summary
Move experiment report rendering logic to Python while preserving output structure and key fields.

## Description
Implement Python report generation from metadata/metrics artifacts and maintain shell-visible command behavior.

## Execution Snapshot (2026-04-04)
- Added Python report module: `src/declutter_dev_local/experiment_report.py`
- Added `experiment_runner report <id>` Python command path.
- Shell `experiment-runner.sh report` now delegates to Python.
- Deterministic errors implemented for missing artifacts:
  - `error=experiment_results_not_found:<id>`
  - `error=experiment_metadata_not_found:<id>`
- Added contract tests for report rendering and missing result error behavior.

## Acceptance Criteria
- [x] Python report renderer reproduces key summary fields.
- [x] Handles missing/partial artifacts with deterministic errors.
- [x] Adds regression tests for report output schema/structure.

## Related
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `docs/contracts/experiment-runner-contract-v1.md`
