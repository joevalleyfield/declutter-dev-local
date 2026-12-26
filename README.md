# Declutter Dev Local

Declutter Dev Local keeps cloud-synced project roots source-centric by routing transient development artifacts (virtualenvs, package caches, Rust `target/` trees, tool state) to OS-local storage outside your repositories — and garbage-collecting orphaned local state once repos or scratch workspaces are deleted.

## How It Works
1. **Render or Activate (Hub)**: Compute a stable `<name>_<hash8>` slug per project and route `python`, `rust`, `node`, and `tmp` caches/environments into OS-local `dev.local` storage.
2. **Integrate Anywhere (Spokes)**: Let shells (`direnv`, `~/.zshenv`, shell hook, `exec`), coding agents (Codex, Claude Code, Antigravity), and IDEs (VS Code / Cursor) pick up the same env automatically.
3. **Audit & Garbage-Collect**: Verify project roots stay clean (`residual=none`) and run `declutter gc` to reclaim gigabytes of orphaned virtualenvs and Rust build trees.

## Quick Start
```bash
# Install as an editable uv tool from this repo
uv tool install --editable .

# Option A — Set it and forget it per repo (recommended for agents + automatic shells)
# Renders .declutter/workspace.env + .codex/config.toml + .claude/settings.local.json
declutter-env render . python

# Option B — One-word interactive activation in any repo (zero repo files)
declutter-env shell-hook zsh --install   # also supports bash, fish, sh/dash
# Then in any Git repo, just type:
declutter

# Option C — Universal zero-shell runner (works in dash, CI, containers, Windows)
declutter-env exec -- uv run pytest

# Verify cleanliness & reclaim orphaned dev.local state
declutter audit .
declutter gc
```

### Why Install the Shell Hook?
A standalone CLI binary cannot modify your current terminal's environment variables. Without the shell hook, interactive activation requires typing `eval "$(declutter-env activate . python)"` in every new tab. With the hook installed, bare `declutter` (or `declutter python node`) detects the Git root and activates it in one word, `declutter --show` previews exports, and subcommands (`declutter gc`, `declutter audit`, `declutter mode`) forward straight to the `declutter` binary.

For full setup recipes across **Shells (`direnv`, `~/.zshenv`, `dash`/`sh`, `exec`)**, **Agents (Codex, Claude Code, Antigravity)**, and **IDEs (VS Code / Cursor)**, see [docs/integration.md](docs/integration.md).

## CLI Surface
| Command | Purpose | Common Usage |
|---|---|---|
| `declutter` | Unified project & lifecycle CLI | `declutter audit .`, `declutter classify --json .`, `declutter mode minimal . --json`, `declutter gc`, `declutter exec -- <cmd>` |
| `declutter-env` | Environment routing, rendering, shell hook, `exec` | `declutter-env render . python --target all`, `declutter-env shell-hook zsh --install`, `declutter-env exec -- uv run pytest`, `declutter-env audit .` |
| `declutterctl` | Low-level planner & `env` namespace | `declutterctl plan . --json`, `declutterctl env exports . python` |

### Core Workflows
```bash
# Render per-repo workspace + selectable spoke targets (codex, claude, direnv, vscode, all, none)
declutter-env render . python --target all
declutter-env render . rust

# Ad-hoc exports / activation (without shell hook)
declutter-env exports . python node
eval "$(declutter-env activate . python)"

# Audit, classify, and preview policy modes
declutter audit --json .
declutter classify --json .
declutter report --json .
declutter mode minimal . --json

# Stale dev.local state, uv venv, and Rust target/ garbage collection
declutter gc                           # dry-run report (python scope)
declutter gc --scope all               # include Rust/Node/top-level dev.local dirs
declutter gc --json                    # machine-readable inventory
declutter gc --gc-script               # emit reviewable bash cleanup script
declutter gc --prune                   # delete confirmed orphaned entries only
```

## Repository Layout
- `src/declutter_dev_local/`: Python-owned CLI, planner, env exports/render/exec, shell hook, audit, classification, mode, and `state_gc`.
- `docs/integration.md`: two-axis Environment (Shells / Agents / IDEs) × Technology integration guide.
- `docs/policy/`: technology policies and shell product contract.
- `docs/contracts/`: machine-checked CLI and output contracts.
- `docs/plan/`: architectural decisions and masterplan reference.
- `tasks/`: tracked work (`tasks/open/`, `tasks/closed/`).

## Docs Map
- Integration guide: [docs/integration.md](docs/integration.md)
- Vision: [docs/vision.md](docs/vision.md)
- Roadmap: [docs/roadmap.md](docs/roadmap.md)
- Policy index: [docs/policy/README.md](docs/policy/README.md)
- Shell product contract: [docs/policy/shell-product.md](docs/policy/shell-product.md)
