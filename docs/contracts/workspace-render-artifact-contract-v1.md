# Workspace Render Artifact Contract v1

## Purpose
Define a pointer-only repository-local `.declutter` model with centralized rendered environment artifacts for shell activation.

## Repository-Local Surface
- Allowed directory: `<project>/.declutter/`
- Allowed file set: exactly one file, `workspace.env`
- Disallowed: additional files, logs, caches, reports, or rendered shell scripts in repo-local `.declutter`

`workspace.env` keys:
- `DECLUTTER_RENDER_VERSION`
- `DECLUTTER_WORKSPACE_SLUG`
- `DECLUTTER_RENDERED_ENV_SH`
- `DECLUTTER_RENDERED_ENV_PS1`
- `DECLUTTER_RENDERED_ENV_CMD`
- `DECLUTTER_RENDER_TECHS`

Constraint:
- `workspace.env` size must be <= 4096 bytes.

Python rendering (`python`, `python-all`, or `all`) also merges
`<project>/.codex/config.toml`, creating its directory and file as needed.
It sets `UV_PROJECT_ENVIRONMENT`, `UV_CACHE_DIR`, `PYTHONPYCACHEPREFIX`, and
`PIP_CACHE_DIR` under `shell_environment_policy.set` to the computed Python
state root plus `uv-project-env`, `uv-cache`, `pycache`, and `pip-cache`,
respectively. It defaults `shell_environment_policy.inherit` to `"all"` only
when absent. Unrelated settings, environment keys, and comments are preserved;
an unchanged config is not rewritten. Invalid TOML or non-table policy/set
values fail rendering without overwriting the config. Non-Python rendering
does not create or modify the Codex config.

## Centralized Artifact Layout
Root: `$DECLUTTER_BASE/workspaces/<slug>/`

Generated files:
- `env.sh` (POSIX shells)
- `env.ps1` (PowerShell)
- `env.cmd` (Windows cmd.exe)
- `render-metadata.json` (machine-readable render metadata)

## Render Inputs
- resolved project root path
- workspace slug
- selected tech set after expansion/deduplication (`python`, `python-all`, `node`, `rust`, `tmp`, `all`)
- effective base root (`DECLUTTER_BASE_OVERRIDE`, then `DECLUTTER_BASE`, then platform default)
- render contract version (`DECLUTTER_RENDER_VERSION`)

## Invalidation Contract
Render is considered stale when any of the following is true:
- `workspace.env` is missing
- any referenced centralized render artifact is missing
- `DECLUTTER_RENDER_VERSION` does not match runtime render version
- requested tech selection differs from `DECLUTTER_RENDER_TECHS`
- `DECLUTTER_WORKSPACE_SLUG` differs from current project slug

Regeneration trigger:
- `declutterctl env render [project] [tech...]` (or `scripts/declutter-env.sh render ...`)

## Activation Behavior
Steady state:
1. Load `<project>/.declutter/workspace.env`
2. Source platform-appropriate centralized artifact (`env.sh` / `env.ps1` / `env.cmd`)

Cold start / stale state:
1. Run render command for current project + tech selection
2. Re-load pointer file and source centralized artifact
3. Fallback only if regeneration fails

## Compatibility and Migration
- Existing `declutter-env.sh exports|activate|apply` workflows remain supported.
- Shell remains compatibility orchestration; value computation and rendering are Python-owned.
- Transition path:
  1. direct eval/export workflows continue to work;
  2. hooks increasingly use pointer + centralized source path for low-overhead steady state.
