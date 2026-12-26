# Task: Python Experiment - Externalized .venv

## Summary
Run controlled comparison of local .venv vs externalized venv with symlink

## Description
Implement Phase 3 Python experiment: compare local .venv against externalized symlink approach.

From `docs/roadmap.md` and `docs/vision.md`:
> Python: Externalized .venv
> - Interpreter discovery, pytest/ruff behavior
> - Rebuild time vs local .venv
> - Symlink breakage scenarios

## Acceptance Criteria
- [x] Creates test project with identical requirements.txt
- [x] Configures local .venv in one project
- [x] Configures externalized .venv with symlink in other
- [x] Tests interpreter discovery (python -c "import sys")
- [x] Tests pytest, ruff, mypy execution
- [x] Measures rebuild time after venv removal
- [x] Tests symlink breakage and recovery
- [x] Documents any tool incompatibilities
- [x] Generates comparison report with recommendations

## Methodology
1. Create two identical test projects with same requirements.txt
2. Project A: Local `.venv` in project root
3. Project B: Externalized venv to `~/.cache/dev.local/store/python/` + symlink `.venv`
4. Test interpreter discovery in both
5. Run pytest, ruff, mypy in both
6. Remove and recreate venv, measure rebuild time
7. Break symlink (rename target), test recovery
8. Document any tool-specific issues

## Metrics to Capture
- `interpreter_discovery_works` (boolean)
- `pytest_works` (boolean)
- `ruff_works` (boolean)
- `mypy_works` (boolean)
- `rebuild_time_seconds`
- `symlink_breakage_recovery_time_seconds`
- `tool_incompatibilities` (list)

## Expected Output
Markdown report in `docs/experiments/python-venv-externalized.md` with:
- Setup details (Python version, dependencies)
- Tool compatibility matrix
- Rebuild time comparison
- Breakage/recovery notes
- Recommendation with confidence level

## Testing
```bash
# Run experiment
./scripts/experiment-runner.sh run python-venv-externalized

# View results
cat .declutter/experiments/python-venv-externalized-*/report.md
```

## Related
- `docs/roadmap.md` (Phase 3: Experiment System Maturation)
- `tasks/closed/013-phase3-experiment-spec-and-runner-contract.md`
- Depends on: experiment-runner infrastructure
- Informs: `docs/policy/python.md`

## Implementation
- Experiment script: `scripts/experiments/python-venv-externalized.sh`
- Experiment spec: `docs/experiments/python-venv-externalized.exp`
- Report output: `docs/experiments/python-venv-externalized.md`
