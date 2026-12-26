# Shell Integration Model Decision (2026-04-04)

## Decision
- Primary model: generated artifacts + pointer (`.declutter/workspace.env` -> centralized `env.sh|env.ps1|env.cmd`)
- Fallback model: direct eval generation via `declutter-env.sh activate` (Python-owned generation path)

## Evaluation Criteria
- Security: minimize dynamic eval surfaces and ad hoc shell parsing.
- UX: fast steady-state activation with low command overhead.
- Portability: native activation artifacts for POSIX, PowerShell, and cmd.
- Observability: explicit render metadata and pointer keys.
- Maintenance cost: keep shell wrappers thin and move business logic to Python.

## Option Comparison
1. Direct eval only
- Pros: simple mental model, no render persistence.
- Cons: subprocess work on each activation path, weaker cross-shell reuse.

2. Generated artifacts only
- Pros: fast steady-state source path, explicit artifacts.
- Cons: needs invalidation contract and render lifecycle management.

3. Hook-centric mixed strategy
- Pros: user-friendly entrypoint, can blend pointer-first + fallback behavior.
- Cons: if hook contains business logic, drift risk grows.

Chosen operating shape:
- Use hook-centric entry with generated-artifact primary behavior.
- Keep direct eval path as compatibility fallback only.

## Required Implementation Shape
- Python owns:
  - export/activate value computation
  - render artifact generation
  - audit policy enforcement
- Shell owns:
  - user entrypoint compatibility wrappers
  - lightweight source/load orchestration only

## Retained Shell Entrypoints (Compatibility Wrappers)
- `scripts/declutter-env.sh`
- `scripts/declutter`
- `scripts/churn-sandbox.sh` (until replaced with Python orchestration)

## Disallowed Patterns
- New business logic in shell wrappers when equivalent Python module path exists.
- New shell-side data parsing contracts for structured payloads (prefer Python parsers).
- New repo-local `.declutter` artifact files beyond `workspace.env`.

## Exception Process
Temporary shell-side implementations are permitted only when:
1. blocker is explicitly documented in task scope,
2. fallback/removal target is assigned to a dated follow-up task,
3. parity tests are added to prevent regressions during migration.

## Alignment With Migration Scorecard / Checkpoints
- Advances checkpoint 2 by completing `declutter-env.sh` high-value migration slice.
- Establishes concrete model for checkpoint 3 experiment-runner migration.
- Supports scorecard direction: shell as compatibility surface, Python as implementation surface.
