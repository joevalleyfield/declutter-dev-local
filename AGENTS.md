# Repository Guidelines

## Project Structure & Module Organization
Core Python code lives in `src/declutter_dev_local/`, exposing `declutter`, `declutter-env`, and `declutterctl` console entrypoints. Tests live in `tests/` and mirror module boundaries with files like `test_cli.py`, `test_planner.py`, and `test_state_gc.py`. Documentation is a first-class artifact: integration and policy playbooks are under `docs/`, and work tracking under `tasks/`.

## Build, Test, and Development Commands
Use Python 3.11+.

- `uv run pytest` runs the test suite configured in `pyproject.toml`.
- `uv run declutterctl plan . --json` exercises the installed CLI against the current repo.
- `python -m pytest` is an acceptable fallback if `uv` is unavailable.
- `uv run declutter-env audit .` checks that transient artifacts stay out of the repo root.
- `uv run declutter gc` scans `dev.local` for orphaned state and virtualenvs (dry-run).

## Coding Style & Naming Conventions
Follow existing Python style: 4-space indentation, type hints on public functions, and small focused modules. Use `snake_case` for functions, variables, and test names; use package/module names consistent with `declutter_dev_local`. Keep shell scripts POSIX/Bash-oriented with defensive flags such as `set -euo pipefail`. No formatter or linter is currently configured, so match the surrounding file style and keep imports, naming, and output formats consistent.

## Testing Guidelines
Pytest is the current test framework. Add tests beside the behavior you change and prefer narrow unit tests over broad integration coverage unless shell behavior is the feature under test. Name files `test_*.py` and test functions `test_<behavior>()`. When changing path logic or CLI output, cover both the happy path and platform-specific edge cases.

## Commit & Pull Request Guidelines
Recent history uses short conventional prefixes such as `feat:`, `cleanup:`, and `tasks:`. Keep commit subjects imperative and scoped to one change. Pull requests should explain the user-visible effect, list the commands you ran to verify the change, and link any relevant task file under `tasks/open/` or `tasks/closed/`. Include output snippets only when they clarify shell or CLI behavior.
