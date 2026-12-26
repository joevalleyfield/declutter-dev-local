# Task: Phase 6 - Experiment Runner Python Orchestration (Umbrella)

## Summary
Introduce a Python-owned orchestration path for experiment spec validation and run execution while preserving shell wrapper compatibility.

## Description
Decompose migration of `scripts/experiment-runner.sh` into bounded slices (`031a`-`031e`) with parity-safe checkpoints.

## Acceptance Criteria
- [x] `031a` complete: Python spec parser/validator landed with tests.
- [x] `031b` complete: Python run-dir/metadata lifecycle landed.
- [x] `031c` complete: Python command execution + failure semantics parity landed.
- [x] `031d` complete: Python report rendering parity landed.
- [x] `031e` complete: shell wrapper simplified to thin delegation with parity tests.

## Related
- `tasks/closed/024-postv1-shell-deprecation-strategy.md`
- `tasks/closed/025-postv1-shell-integration-model-decision.md`
- `tasks/closed/013-phase3-experiment-spec-and-runner-contract.md`
- `tasks/closed/031a-phase6-experiment-spec-parser-validator.md`
- `tasks/closed/031b-phase6-experiment-run-metadata-lifecycle.md`
- `tasks/closed/031c-phase6-experiment-execution-engine-parity.md`
- `tasks/closed/031d-phase6-experiment-report-rendering-parity.md`
- `tasks/closed/031e-phase6-experiment-runner-shell-wrapper-thin-delegation.md`
