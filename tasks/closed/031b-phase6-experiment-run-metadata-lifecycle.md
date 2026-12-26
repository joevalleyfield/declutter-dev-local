# Task: Phase 6b - Experiment Run Metadata Lifecycle

## Summary
Move experiment run directory and metadata lifecycle management to Python.

## Description
Implement Python-owned run-id generation, result directory creation, and metadata initialization/update behaviors while preserving contract fields.

## Execution Snapshot (2026-04-04)
- Added Python run lifecycle module: `src/declutter_dev_local/experiment_run.py`
- Implemented:
  - run ID generation (`<name>-YYYYMMDD-HHMMSS`)
  - result directory creation under `.declutter/experiments/<experiment_id>/`
  - initial metadata write with contract fields and status (`running`/`dry-run`)
  - status updates with optional `output_file`
- Added tests: `tests/test_experiment_run.py`

## Acceptance Criteria
- [x] Creates run ID and result directory with parity-safe layout.
- [x] Writes initial metadata contract fields including status lifecycle.
- [x] Updates status transitions (`running`, `completed`, `failed`, `dry-run`) consistently.
- [x] Includes tests for metadata fields and status transitions.

## Related
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `docs/contracts/experiment-runner-contract-v1.md`
