# Task: Hub-and-Spoke Integration (Environment × Technology)

## Summary
Unify `declutter-dev-local` integration around two orthogonal axes — **Environment** (Shells, Agents, IDEs) and **Technology** (`python`, `python-all`, `rust`, `node`, `tmp`, `all`) — so humans, coding agents, and IDEs all consume the same rendered workspace state without ad-hoc workarounds.

## Status
- State: `done` (implemented and verified on 2026-12-26)

## Motivation
Today, integration across shells and agents is uneven:
- `env_render.py` hardcodes 4 Python env vars when writing `.codex/config.toml`, ignoring Rust/Node/tmp exports.
- Claude Code (`.claude/settings.local.json`) and IDEs (`.vscode/settings.json`) have no renderer emitters.
- `dash` / POSIX `sh` without `direnv` has no automatic startup file like `~/.zshenv`, `_POSIX_HOOK` in `shell_hook.py` uses `[[ == ]]`, and there is no universal zero-shell `exec` spoke.
- `README.md` does not clearly explain *why* the shell hook exists or how `render`, `direnv`, `~/.zshenv`, agent configs, and `exec` fit together as deliberate spokes.

## Design: Two Orthogonal Axes

### Axis 1: Environment (Spokes)
All spokes consume the same canonical `exported_pairs` produced by `declutter-env render` (the single hub):
1. **Shells** (interactive & batch):
   - `direnv`: optional 2-line `.envrc` pointer sourcing `.declutter/workspace.env` + `$DECLUTTER_RENDERED_ENV_SH`.
   - Non-interactive startup: `~/.zshenv` / `$BASH_ENV` / `$ENV` (with documented walk-up helper).
   - Interactive shell hook: `declutter-env shell-hook [zsh|bash|fish|sh|dash] [--install]` (POSIX `[ = ]`, zero bashisms).
   - Windows: `workspaces/<slug>/env.ps1` and `env.cmd`.
   - Universal zero-shell fallback: `declutter-env exec [project] [tech...] -- <cmd...>` (and `declutter exec`), creating dirs + `provenance.json` and executing `<cmd...>` directly without shell startup files or `eval`.
2. **Agents** (invisible to the agent):
   - **Codex**: `.codex/config.toml` (`shell_environment_policy.set`) — populated from **all** rendered `exported_pairs` (non-destructive merge via `tomlkit`).
   - **Claude Code**: `.claude/settings.local.json` (`"env"`) — populated from **all** rendered `exported_pairs` (non-destructive JSON merge).
   - **Antigravity**: inherits `~/.zshenv` on macOS, `direnv` / `$BASH_ENV` on Linux, or `declutter-env exec` as fallback.
3. **IDEs**:
   - **VS Code / Cursor / Antigravity IDE**: `.vscode/settings.json` (`python.defaultInterpreterPath` pointing at `UV_PROJECT_ENVIRONMENT/bin/python` when Python is selected; non-destructive JSON merge).

### Axis 2: Technology
- `python`, `python-all`, `rust`, `node`, `tmp`, `all` — all flow through the same `exported_pairs` pipeline into every selected Environment spoke.

### Render Targets & Safety
- Always written by `declutter-env render`:
  - `workspaces/<slug>/env.{sh,ps1,cmd}` (with concise manual-sourcing header comments)
  - `workspaces/<slug>/render-metadata.json`
  - `.declutter/workspace.env`
- Composable `--target` emitters (default `codex,claude`; opt-in `direnv,vscode`; `--target all` / `--target none`):
  - Keeps potentially Git-tracked files (`.envrc`, `.vscode/settings.json`) opt-in while keeping local agent configs automatic and non-destructive.

## Acceptance Criteria
- [x] `env_render.py` passes all `exported_pairs` (across Python, Rust, Node, tmp) to `.codex/config.toml` and `.claude/settings.local.json` via non-destructive merges.
- [x] `declutter-env render` supports `--target` (`codex`, `claude`, `direnv`, `vscode`, `all`, `none`), including non-destructive `.vscode/settings.json` and 2-line `.envrc` pointer emission.
- [x] Rendered `env.{sh,ps1,cmd}` include concise manual-sourcing header comments.
- [x] `declutter-env exec [project] [tech...] -- <cmd...>` (and `declutter exec`) executes commands under the resolved env + `provenance.json` with zero shell `eval`.
- [x] `shell_hook.py` uses POSIX `[ = ]` and supports `sh`/`dash` alongside `zsh`/`bash`/`fish`.
- [x] `docs/integration.md` documents the **Environment (Shells / Agents / IDEs) × Technology** matrix with copy-pasteable setup snippets, and `README.md` clearly sells the hub-and-spoke story (including why the shell hook exists).
- [x] Unit and CLI tests cover all new emitters, `exec`, and `sh`/`dash` hooks; full `pytest` passes.

## Out of Scope
- Future inception seed (separate effort): Rust implementation of `declutter-dev-local` (motivation: startup & `gc` filesystem-walk performance, zero Python runtime dependency).

## Related
- `src/declutter_dev_local/env_render.py`
- `src/declutter_dev_local/env_exports.py`
- `src/declutter_dev_local/shell_hook.py`
- `src/declutter_dev_local/env_cli.py`
- `src/declutter_dev_local/declutter_cli.py`
- `docs/roadmap.md`
- `README.md`
