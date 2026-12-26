# Shell Surface Inventory (2026-04-04)

## Scope
User-facing and orchestration scripts in `scripts/`, tagged by migration role:
- `wrapper`: thin shell launcher into Python module.
- `bridge`: shell composition layer that orchestrates Python + legacy shell paths.
- `business-logic`: primary implementation still in shell.

## Inventory
| Script | LOC | Tag | Notes |
|---|---:|---|---|
| `scripts/audit-static.sh` | 13 | wrapper | Python module launcher (`declutter_dev_local.static_audit`). |
| `scripts/audit-dynamic.sh` | 13 | wrapper | Python module launcher (`declutter_dev_local.dynamic_audit`). |
| `scripts/analyze-global-caches.sh` | 13 | wrapper | Python module launcher (`declutter_dev_local.global_cache_analysis`). |
| `scripts/classify.sh` | 13 | wrapper | Python module launcher (`declutter_dev_local.classification`). |
| `scripts/recommend.sh` | 13 | wrapper | Python module launcher (`declutter_dev_local.recommendations`). |
| `scripts/declutter` | 337 | bridge | User-facing command mux; still has shell JSON shaping + orchestration logic. |
| `scripts/declutter-env.sh` | 442 | business-logic | Core env export/activate/shell-hook/audit logic. Highest migration leverage. |
| `scripts/declutterctl.sh` | 141 | business-logic | Path/slug/base computation and janitor logic still shell-owned. |
| `scripts/experiment-runner.sh` | 601 | business-logic | Spec parsing/orchestration/reporting still shell-owned. |
| `scripts/churn-sandbox.sh` | 197 | business-logic | Sandbox lab orchestration in shell. |
| `scripts/test-paths.sh` | 89 | business-logic | Experiment/report helper, shell-owned. |
| `scripts/experiments/python-venv-externalized.sh` | 119 | business-logic | Experiment scenario implementation. |
| `scripts/experiments/node-pnp-vs-symlink.sh` | 145 | business-logic | Experiment scenario implementation. |

## Baseline Scorecard
- Total shell script LOC in `scripts/`: `2136`.
- Wrapper LOC: `65` (5 scripts x 13 LOC).
- Bridge LOC: `337`.
- Business-logic LOC: `1734`.
- Business-logic script count: `7` (excluding scenario scripts), `9` (including scenario scripts).

## Priority Order For Migration
1. `declutter-env.sh`: move env mapping/export/activation/audit behavior to Python; keep shell wrapper compatibility.
2. `experiment-runner.sh`: move spec parse + run orchestration + report rendering to Python command.
3. `declutterctl.sh`: move path model/hash/base/janitor into Python shared library surface.
4. `scripts/declutter`: reduce bridge logic to argument routing and output passthrough.

## Immediate Execution Slice
First concrete migration slice (next implementation task):
- `declutter-env.sh` path and export/activate planning logic moves to Python command surface.
- Shell keeps `eval`-friendly output and hook compatibility, but delegates value computation to Python.

## Slice 1 Notes (Implemented)
- `scripts/declutter-env.sh` now delegates `exports`, `activate`, `apply`, and python-minimal variants to Python (`declutterctl env exports|activate`).
- Python now owns deterministic env/export/activate value computation, including `DECLUTTER_BASE_OVERRIDE`.
- Remaining shell-owned areas in `declutter-env.sh` are intentionally compatibility-focused for now:
  - shell hook rendering/install (`shell-hook`, rc-file mutation),
  - shell-local `audit` behavior pending the broader audit unification decision.
