# Task: Phase 6e - Experiment Runner Shell Wrapper Thin Delegation

## Summary
Reduce `experiment-runner.sh` to compatibility wrapper over Python orchestration commands.

## Description
Replace shell business logic with delegation to Python entrypoints after parity slices land.

## Execution Snapshot (2026-04-04)
- `scripts/experiment-runner.sh` now delegates all subcommands to Python:
  - `list` -> `declutter_dev_local.experiment_runner list`
  - `run` -> `declutter_dev_local.experiment_runner run`
  - `report` -> `declutter_dev_local.experiment_runner report`
  - `clean` -> `declutter_dev_local.experiment_runner clean`
- Shell business logic removed from parser/validator, execution, status updates, and report rendering.
- Added regression coverage for list/report/clean behavior.

## Acceptance Criteria
- [x] `experiment-runner.sh` delegates list/run/report/clean to Python orchestration.
- [x] Wrapper retains user-facing command compatibility.
- [x] Shell script business logic is minimized to argument routing and environment setup.
- [x] Parity tests verify shell and Python outputs/exit codes for core flows.
- [x] Remaining shell-only behavior is documented.

## Related
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `tasks/closed/031a-phase6-experiment-spec-parser-validator.md`
- `tasks/closed/031b-phase6-experiment-run-metadata-lifecycle.md`
- `tasks/closed/031c-phase6-experiment-execution-engine-parity.md`
- `tasks/closed/031d-phase6-experiment-report-rendering-parity.md`
