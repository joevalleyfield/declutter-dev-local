# Integration Guide (Environment × Technology)

Declutter is designed to be **invisible infrastructure**: configure it once per machine and per repo, then let humans, coding agents, and IDEs take clean project roots for granted.

The integration model has **two orthogonal axes**:
- **Technology axis** (`python`, `python-all`, `rust`, `node`, `tmp`, `all`): decides *which* environment variables and local storage paths are generated.
- **Environment axis** (**Shells**, **Agents**, **IDEs**): decides *how* those same environment variables are ingested by whatever host environment is running your command.

## The Hub: `declutter-env render`
Running `declutter-env render` once in a repository computes the plan for your selected technologies and writes:
1. Centralized env files under `dev.local/workspaces/<slug>/`:
   - `env.sh` (POSIX `sh`/`dash`/`bash`/`zsh`)
   - `env.ps1` (PowerShell)
   - `env.cmd` (Windows `cmd.exe`)
   - `render-metadata.json` (provenance for `declutter gc`)
2. A tiny repo-local pointer at `.declutter/workspace.env`.
3. Selected target adapters (`--target`, default `codex,claude`; opt-in `direnv,vscode`; or `all` / `none`).

```bash
# Default: renders workspace pointer + Codex + Claude Code configs
declutter-env render . python

# Include direnv (.envrc pointer) and VS Code/Cursor interpreter path
declutter-env render . python --target all

# Rust or multi-tech repo
declutter-env render . rust
declutter-env render . python node --target codex,claude,direnv
```

---

## Axis 1: Environment Spokes

### 1. Shells (Interactive & Batch)

#### A. Interactive Shell Hook (`zsh`, `bash`, `fish`, `sh`/`dash`)
A standalone binary cannot mutate your current shell's environment variables. Without the hook, you would have to type `eval "$(declutter-env activate . python)"` in every new terminal tab.

Installing the shell hook turns that into a **one-word interactive command**:
- Type `declutter` (or `declutter python node`) from anywhere inside a Git repo to activate it in your current shell — with zero files written to the repo.
- Type `declutter --show` to preview exports without applying them.
- Subcommands like `declutter gc`, `declutter audit`, and `declutter mode` forward straight through to the installed `declutter` binary.

```bash
# Install into ~/.zshrc (or bash -> ~/.bashrc, fish -> config.fish, sh/dash -> ~/.profile)
declutter-env shell-hook zsh --install

# Or load immediately into the current shell
eval "$(declutter-env shell-hook zsh)"
```

#### B. `direnv` (Automatic `cd`-time load and unload)
If `direnv` is installed, emit a managed `.envrc` pointer block that delegates to `.declutter/workspace.env`:
```bash
declutter-env render . python --target direnv
direnv allow
```
Because `.envrc` only points at `.declutter/workspace.env`, you never hand-maintain paths in `.envrc`.

#### C. Non-Interactive / Batch Startup (`~/.zshenv`, `$BASH_ENV`, `$ENV`)
For `zsh` subshells (including non-interactive agent tool shells on macOS), add a small walk-up loader in `~/.zshenv` so subdirectories work even without `direnv`:
```zsh
# Load .declutter/workspace.env from current or ancestor directory
_declutter_autoload() {
  local dir="$PWD"
  while [[ "$dir" != "/" ]]; do
    if [[ -f "$dir/.declutter/workspace.env" ]]; then
      source "$dir/.declutter/workspace.env" 2>/dev/null
      if [[ -n "${DECLUTTER_RENDERED_ENV_SH:-}" && -f "$DECLUTTER_RENDERED_ENV_SH" ]]; then
        source "$DECLUTTER_RENDERED_ENV_SH" 2>/dev/null
      fi
      return 0
    fi
    dir="${dir:h}"
  done
}
[[ -z "${UV_PROJECT_ENVIRONMENT:-}" ]] && _declutter_autoload
```

#### D. `dash` / POSIX `sh`, CI, Containers, and Windows (`declutter-env exec`)
Non-interactive `dash` (`/bin/sh -c ...`) reads no startup files at all. When the host shell gives you neither `direnv` nor a startup hook, use the universal zero-shell spoke:
```sh
declutter-env exec -- uv run pytest
declutter-env exec . rust -- cargo test
declutter exec . python node -- npm test
```
`exec` computes the env in Python, ensures the local dirs and `provenance.json` exist, and runs your command directly — identical behavior across `dash`, `fish`, `cmd.exe`, PowerShell, CI, and containers.

---

### 2. Coding Agents
Agents shouldn't have to remember declutter commands any more than humans do. All agent emitters receive **every** env var for your selected technologies (not just Python):

- **Codex** (`.codex/config.toml`): rendered by default (`--target codex`). Non-destructively merges all selected technology env vars into `[shell_environment_policy.set]` while preserving comments, `inherit`, `exclude`, and custom keys.
- **Claude Code** (`.claude/settings.local.json`): rendered by default (`--target claude`). Non-destructively merges all selected technology env vars into `"env"` in the local-only settings file.
- **Antigravity**: inherits `~/.zshenv` automatically on macOS; on Linux/Windows without `~/.zshenv`, use `direnv` or `declutter-env exec -- <cmd>`.

---

### 3. IDEs
Language servers and test runners often ignore shell hooks and look for an explicit interpreter path:
- **VS Code / Cursor / Antigravity IDE** (`.vscode/settings.json`): opt-in via `--target vscode` (or `--target all`). Non-destructively sets `"python.defaultInterpreterPath"` to `<UV_PROJECT_ENVIRONMENT>/bin/python` (or `Scripts/python.exe` on Windows) while preserving all existing settings.

---

## Axis 2: Technology Profiles
| Profile | Environment Variables Managed | Policy Doc |
|---|---|---|
| `python` (default) | `PYTHONPYCACHEPREFIX`, `PIP_CACHE_DIR`, `UV_CACHE_DIR`, `UV_PROJECT_ENVIRONMENT` | [docs/policy/python.md](policy/python.md) |
| `python-all` | `python` + `XDG_CACHE_HOME`, `XDG_STATE_HOME`, `XDG_DATA_HOME`, `PYTEST_ADDOPTS`, `MYPY_CACHE_DIR`, `RUFF_CACHE_DIR` | [docs/policy/python.md](policy/python.md) |
| `rust` | `CARGO_TARGET_DIR`, `CARGO_HOME` | — |
| `node` | `npm_config_cache`, `npm_config_tmp`, `npm_config_userconfig` | [docs/policy/node.md](policy/node.md) |
| `tmp` | `TMPDIR` | — |
| `all` | `python-all` + `node` + `rust` + `tmp` | — |
