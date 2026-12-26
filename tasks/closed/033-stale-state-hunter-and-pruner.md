# Task: Stale `dev.local` State & `uv` Venv Hunter / Pruner

## Summary
Design and implement a Python-owned scanner and safe pruner in `declutter-dev-local` to discover, classify, and garbage-collect orphaned per-project `uv` caches, virtual environments, and sibling `dev.local` state directories after repositories or scratch workspaces are deleted or archived.

## Status
- State: `done` (implemented, verified by unit/CLI tests, and executed live: pruned 31 slugs / 71 paths / 4.1 GB logical on 2026-12-26)
- Trigger: Deleting `~/Documents/Archive/Code/toas-py315` (2026-12-26) left `~/Library/Caches/dev.local/state/python/toas-py315_e632aeb0/` orphaned; prior manual audit (2026-12-24) found 41 dirs in `state/python/` (8 confirmed orphaned project venvs, 3 edge cases, 20 `repo_*` dirs, 10 live).

## Verified Current State & Evidence
- **Slug & path computation** (`src/declutter_dev_local/planner.py`, `src/declutter_dev_local/env_exports.py`):
  - `project_slug(project_root)` computes `<basename>_<md5(resolved_path)[:8]>`.
  - `declutter-env activate` creates `{base}/{slug}` (`DECLUTTER_ROOT`) and per-tech dirs (`state/python/{slug}`, `state/node/{slug}`, `build/rust/{slug}/target`, etc.) via `mkdir -p`, without writing any provenance marker.
  - `declutter-env render` (`src/declutter_dev_local/env_render.py`) writes `{base}/workspaces/{slug}/render-metadata.json` containing `project_root`, but only for rendered workspaces (5 of 41 current Python state dirs).
- **Existing global cache tool** (`src/declutter_dev_local/global_cache_analysis.py`, `scripts/analyze-global-caches.sh`):
  - Only inspects fixed machine-global caches (`~/.npm/_cacache`, `~/.cache/pip`, `~/.cargo/registry/*`, etc.) and generates age-based `find -mtime +N -delete` scripts.
  - Has no awareness of `dev.local`, `uv` caches/venvs, or project-root liveness.
- **Observed on-disk `~/Library/Caches/dev.local/` footprint (2026-12-26)**:
  - `state/python/`: **46 GB** across 41 `<slug>` dirs (`uv-project-env`, `uv-cache`, `pip-cache`, `pycache`).
  - `state/python-venvs/`: 21 symlinks pointing to `../python/<slug>/uv-project-env` (will dangle if `state/python/<slug>` is pruned alone).
  - `build/rust/`: **100 GB** across 24 `<slug>` dirs (mostly `omega-cycle-*` scratch workspaces).
  - `workspaces/`: 5 `<slug>` dirs with `render-metadata.json`.
  - Top-level `dev.local/<slug>/`: ~62 empty stub dirs created by `mkdir -p "$DECLUTTER_ROOT"`.
- **Critical provenance pitfall observed on disk**:
  - `state/python/Projects_c026b5b4/uv-project-env/.../toas-0.1.0.dist-info/direct_url.json` points to `file://<home>/Documents/Projects/toas`, whose slug is `toas_d7ca6ef3` (not `Projects_c026b5b4`). Walking up to `<home>/Documents/Projects` matches `Projects_c026b5b4`. Any provenance hint **must** be hash-verified (`project_slug(candidate) == slug`) before attributing ownership.

## Proposed Design

### 1. Module & CLI Surface
- New Python module: `src/declutter_dev_local/state_gc.py` (Python-first, per `docs/roadmap.md`).
- Unified CLI subcommand on `declutter` (`src/declutter_dev_local/declutter_cli.py`):
  - `declutter gc` (default: read-only dry-run report, human summary)
  - `declutter gc --json` (machine-readable inventory + classification + byte counts)
  - `declutter gc --gc-script [PATH]` (emit reviewable bash cleanup script; no deletion)
  - `declutter gc --prune` (opt-in deletion of **confirmed `orphaned`** entries only, plus cleaning dangling symlinks in `state/python-venvs/` and empty sibling `dev.local/<slug>` / `workspaces/<slug>` dirs for pruned slugs)
  - `declutter gc --scope python|all` (default `python`; `all` includes `build/rust`, `state/node`, `build/node`, `history/git`)
  - `declutter gc --scan-root PATH` (repeatable; augments default live-root scan for hash matching)
  - `declutter gc --include-slug SLUG` (explicit opt-in to include a `review` slug in `--prune` / `--gc-script`)

### 2. Provenance Resolution Pipeline (Hash-Verified)
Every candidate `project_root` is accepted **only if** `project_slug(candidate) == entry.slug` (checking both the candidate and its ancestors up to `$HOME` / filesystem root):
1. **Explicit metadata**: `workspaces/<slug>/render-metadata.json` (`project_root`) and new lightweight provenance marker (`<base>/<slug>/provenance.json`, written on future `activate`).
2. **Python venv metadata**: `uv-project-env/lib/python*/site-packages/*.dist-info/direct_url.json` (`file://...`) and `*.pth` path entries.
3. **Bytecode mirror hints**: directory prefixes under `pycache/` matching `/<...>/<slug_name>`.
4. **Live-root hash scan**: bounded-depth scan of default roots (`~`, `~/Documents`, `~/Documents/Projects`, `~/Work`, plus `--scan-root`) matching `project_slug(dir) == slug`.

### 3. Classification State Machine
Each discovered `<slug>` is classified into one of three buckets with an explicit `reason` and `evidence` list:
- **`live`**: Hash-verified `project_root` exists on disk **and** looks like a real project boundary (VCS marker `.git`/`.jj` or project manifest via `project_boundary.py`).
- **`orphaned`**: Hash-verified `project_root` was resolved (via provenance marker, `render-metadata.json`, `direct_url.json`, `.pth`, or `pycache`) **and** that path no longer exists on disk.
- **`review`** (never auto-pruned by `--prune` without explicit `--include-slug`):
  - `non_project_root`: Hash-verified path exists on disk, but is not a project root (e.g. `~/Documents`, `~/Documents/Projects`, `~`).
  - `unmapped_empty_stub`: No provenance resolved and directory contains no venv / negligible content (e.g. `repo_*` test artifacts).
  - `unmapped_with_data`: No provenance resolved, but directory contains non-trivial files/venv.

### 4. Forward Provenance Marker (Optional Slice)
- Update `render_activate()` in `src/declutter_dev_local/env_exports.py` to write `{base}/{slug}/provenance.json` (or `.declutter-origin`) when creating `$DECLUTTER_ROOT` so all future activations (Python, Rust, Node, scratch workspaces) have authoritative provenance without relying on heuristics.

## Decisions to Align Before Implementation
1. **Scope default**: Group by `<slug>` across `dev.local` with `--scope python` (default, including sibling `state/python-venvs/<slug>` symlinks + `<base>/<slug>` stub) and `--scope all` (adding `build/rust`, `state/node`, etc.), vs. strictly `state/python/` only?
2. **CLI name**: `declutter gc` vs. `declutter cache` vs. `declutter state gc`?
3. **Activation provenance marker**: Should `declutter-env activate` emit a small shell line writing `{base}/{slug}/provenance.json` (idempotent, only if missing or changed), or keep `activate` strictly `export` + `mkdir -p` and rely on `render` + heuristics? (Note: changing `render_activate()` output affects `test_env_exports_parity.py` and `docs/contracts/env-exports-contract-v1.md`.)
4. **Empty unmapped stubs (`repo_*`)**: Keep under `review` requiring `--include-slug` / `--prune-empty-unmapped`, or classify empty `repo_*` dirs with zero files differently?

## Acceptance Criteria
- [x] `state_gc.py` discovers all `<slug>` entries under `detect_dev_local_base()` (respecting `DECLUTTER_BASE_OVERRIDE` / `--base`) and computes accurate disk usage per entry.
- [x] Hash-verified provenance resolution correctly resolves `render-metadata.json`, `direct_url.json`, `.pth`, `pycache`, and live-root scans without false attribution (e.g. `Projects_c026b5b4` is never misattributed to `toas`).
- [x] Classification cleanly separates `live`, `orphaned`, and `review` (with explicit reason codes).
- [x] Default mode is dry-run; `--json` outputs a stable, deterministic schema; `--gc-script` generates a reviewable cleanup script; `--prune` removes only `orphaned` entries (and dangling symlinks) and refuses to delete outside `dev_local_base`.
- [x] Unit tests cover provenance verification, hash mismatch rejection, non-project parent detection, dry-run/JSON/script/prune flows, and cross-platform path handling.
- [x] Full `uv run pytest` passes.

## Related
- `src/declutter_dev_local/planner.py`
- `src/declutter_dev_local/env_exports.py`
- `src/declutter_dev_local/env_render.py`
- `src/declutter_dev_local/project_boundary.py`
- `src/declutter_dev_local/global_cache_analysis.py`
- `src/declutter_dev_local/declutter_cli.py`
- `docs/policy/python.md`
- `docs/roadmap.md`
