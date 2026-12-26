# Task: Post-v1 - uv Tool Entrypoints for `declutter-env` and `declutter`

## Summary
Expose the Python-owned command surface as first-class `uv tool` executables so users can run env export/activation and unified declutter commands without repo-local shell script paths.

## Description
Ship console scripts for:
- `declutter-env` first (env export/activate/audit/render workflow).
- `declutter` second (unified wrapper-style command surface).

Sequence is intentional: land env workflow operationally first, then broaden to unified command entrypoint.

## Acceptance Criteria
- [x] `pyproject.toml` exposes `declutter-env` and `declutter` in `[project.scripts]`.
- [x] `declutter-env` supports `exports`, `activate`, `apply`, `render`, and `audit`.
- [x] `declutter` supports `audit`, `classify`, `report`, `mode`, `apply`, and `experiment`.
- [x] README includes explicit `uv tool install --from . declutter-dev-local` and `uv tool run --from . ...` usage for env activation.
- [x] Tests added for both entrypoints and full suite passes.

## Related
- `tasks/closed/029-phase5-declutter-env-python-migration-slice1.md`
- `tasks/closed/031e-phase6-experiment-runner-shell-wrapper-thin-delegation.md`
- `docs/roadmap.md`
- `src/declutter_dev_local/env_cli.py`
- `src/declutter_dev_local/declutter_cli.py`
