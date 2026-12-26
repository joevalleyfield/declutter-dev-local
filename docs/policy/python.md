# Python Policy

## Churn profile
- Virtual env directories (`.venv`, `venv`) are large and noisy.
- Bytecode and tool caches (`__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`).

## Viable approaches
1. Keep venv in project for maximal compatibility; move caches out.
2. Externalize venv to local declutter path; symlink `.venv`.
3. Use tool-managed env stores (uv/pyenv/conda) and generate shell pointers.

## Current recommended default
- Default to an externalized uv environment under the declutter state path.
- Treat cloud-backed roots as requiring an externalized env, not just preferring one.
- Reason: macOS/iCloud can add the hidden attribute to files in dotfolders, and Python `.pth` processing may then skip those files.
- Keep caches in OS-local declutter paths via env vars when supported.
- A project-local `.venv` remains a compatibility fallback for non-cloud roots, but it is no longer the preferred default.

## Rollback
- Unset `UV_PROJECT_ENVIRONMENT` or stop using `declutter-env.sh`.
- Recreate a project-local `.venv` from lock/requirements if a tool requires it.

## Validation checklist
- Interpreter discovery works in shell and editor.
- `pytest`, `ruff`, type checks use expected env.
- No unexpected writes in cloud-mounted project root.
- `UV_PROJECT_ENVIRONMENT` resolves outside the repo and does not use a dotfolder path.
