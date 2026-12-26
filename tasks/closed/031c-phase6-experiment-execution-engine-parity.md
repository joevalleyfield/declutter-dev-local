# Task: Phase 6c - Experiment Execution Engine Parity

## Summary
Implement Python command execution path with parity for failure semantics and metrics capture.

## Description
Move setup/command execution loops, output capture, metrics JSONL emission, and fail-fast behavior to Python.

## Execution Snapshot (2026-04-04)
- Added Python execution engine module: `src/declutter_dev_local/experiment_exec.py`
- Implemented:
  - ordered setup + command execution
  - fail-fast on first non-zero command
  - metrics JSONL emission (`command`, `exit_code`, `duration_seconds`)
  - stdout artifact writing per command
- Added tests: `tests/test_experiment_exec.py`
- Shell runner `run` path now delegates to Python runner module for execution lifecycle.
- Added end-to-end contract test for fail-fast error semantics in `tests/test_experiment_runner_contract.py`.

## Acceptance Criteria
- [x] Python execution path runs setup and command steps in order.
- [x] Failure exits and `error=experiment_command_failed:<cmd>` behavior preserved.
- [x] Metrics emission includes command, exit code, and duration.
- [x] Tests cover success and fail-fast behavior.

## Related
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `docs/contracts/experiment-runner-contract-v1.md`
