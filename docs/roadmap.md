# Roadmap

## Planning Horizon
This roadmap tracks delivery sequencing and outcomes. Detailed implementation design lives in `tasks/open/` and `tasks/closed/`.

## Current State (As of 2026-12-26)
- Python-owned `uv tool` entrypoints (`declutter`, `declutter-env`, `declutterctl`) are the primary user-facing surface; shell scripts under `scripts/` are thin compatibility wrappers plus sandbox helpers.
- Phases 1–6 (env parity, audit/classification, experiment runner, recommendations/modes, centralized `env render` + `.codex/config.toml`, and `uv tool` entrypoints) are complete (`tasks/closed/001`–`032`).
- Local storage lifecycle (`declutter gc` in `tasks/closed/033`) is implemented with hash-verified provenance resolution (`provenance.json`, `render-metadata.json`, Python `direct_url.json`/`.pth`/`pycache`, Rust Cargo `.d` dep-info, and live-root scanning), `last_modified` tracking, and safe opt-in pruning.
- `declutter-env activate` emits a deterministic `{base}/{slug}/provenance.json` marker so future Python, Rust, and Node activations have authoritative provenance.

## Migration Pressure (Post-v1 Operating Rule)
Goal: convert shell from implementation surface to compatibility surface on a schedule.

Rules:
- New behavior ships Python-first; shell changes are wrapper-only unless explicitly approved as an exception.
- For each new command capability, Python implementation and tests must land in the same change.
- Shell wrappers can expose capabilities, but should delegate to Python modules/CLI.

Progress scorecard:
- Primary metric: percent of user-facing command behaviors implemented in Python.
- Secondary metric: count of shell scripts containing business logic (excluding thin wrappers).
- Quality gate: parity/contract tests must pass before removing any shell path.

Phase gates:
1. By first post-v1 planning checkpoint:
   - Shell logic inventory is complete and tagged as `wrapper`, `bridge`, or `business-logic`.
   - Any new features merged after this checkpoint follow Python-first rule.
2. By second checkpoint:
   - `declutter-env.sh` logic map is complete with Python ownership targets for each function family.
   - At least one high-value shell business-logic path is replaced by Python with parity tests.
3. By third checkpoint:
   - `experiment-runner.sh` has a Python execution path for spec validation + run orchestration.
   - Remaining shell responsibilities are explicitly documented as compatibility-only.

## Product Direction: Mode-Driven Project Operation
Goal: let users express intent as a mode and have declutter operate at detected project scope.

Concept:
- User input starts with mode intent (for example: "turn on zero mode").
- System resolves project boundary automatically with deterministic heuristics.
- Pipeline runs at project scope: classify -> audit -> recommendations -> apply (with safety gates).

Project boundary heuristic order:
1. Explicit path argument when provided.
2. VCS root discovery (`.git`).
3. Workspace markers (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`).
4. Nearest common ancestor of active files/context.

Boundary guardrails:
- Stop at nested repo boundaries unless explicitly opted in.
- Do not auto-expand above home/workspace roots.
- Emit boundary confidence and rationale in command output.

## Phase 1: Shell-to-Python Parity Core
Goal: move deterministic env/path logic into Python without breaking shell workflows.

Key outcomes:
- `declutterctl env exports` reaches contract parity.
- Shell entrypoints remain compatibility wrappers.
- Regression tests lock current output contracts.

Done when:
- Python exports pass parity tests for `python`, `python-all`, `node`, `rust`, `tmp`, and `all`.
- Existing shell workflows continue to work unchanged.

Task links:
- `tasks/closed/011-phase1-python-env-parity-program.md`
- `tasks/closed/016-phase1-env-exports-contract-v1.md`
- `tasks/closed/017-phase1-parity-test-harness-for-env-exports.md`
- `tasks/closed/018-phase1-python-env-exports-implementation.md`
- `tasks/closed/009-shell-cli-wrapper.md`

## Phase 2: Audit & Classification
Goal: make audit and classification behavior Python-owned and testable.

Key outcomes:
- `declutterctl env audit` reaches behavioral parity.
- Classification outputs use a stable schema.

Done when:
- Audit parity is demonstrated by tests.
- Output format is stable enough for downstream automation.

Task links:
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- `tasks/closed/019-phase2-audit-output-contract-v1.md`
- `tasks/closed/020-phase2-python-audit-cli-parity.md`
- `tasks/closed/001-audit-static-scan.md`
- `tasks/closed/002-classification-engine.md`
- `tasks/closed/005-audit-dynamic-monitoring.md`
- `tasks/closed/008-global-cache-analysis.md`

## Phase 3: Experiment System Maturation
Goal: harden experiment execution/reporting and reduce brittle shell parsing.

Key outcomes:
- Structured experiment spec handling replaces ad hoc parsing.
- Reporting and metrics have explicit contracts.
- Failure paths have clear, testable semantics.

Done when:
- Experiment runs are reproducible across repeated runs.
- Failures produce consistent exit/status/report behavior.

Task links:
- `tasks/closed/013-phase3-experiment-spec-and-runner-contract.md`
- `tasks/closed/004-experiment-node-pnp-vs-symlink.md`
- `tasks/closed/006-experiment-python-venv-externalized.md`
- `tasks/closed/007-experiment-cross-platform-paths.md`

## Phase 4: Recommendations & Apply Flows
Goal: enable guided adoption from audit evidence to policy application.

Key outcomes:
- Recommendations are generated from detected tech profile and policy defaults.
- Apply modes are explicit (`minimal`, `aggressive`, `zero`) with rollback paths.

Done when:
- End-to-end detection → recommendation → apply flow is documented and tested.
- `mode` intent maps to explicit policy bundles with preview and rollback support.
- Project-boundary detection behavior is deterministic and explainable.

Task links:
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
- `tasks/closed/010-recommendations-engine.md`
- `tasks/closed/009-shell-cli-wrapper.md`
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/022-mode-command-contract-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`

Near-term bridge milestone:
- Add `declutter mode <name> [path]`:
  - Resolves boundary using heuristic order.
  - Prints boundary + confidence + rationale.
  - Produces recommendation preview before apply.

## Cross-Cutting Risks
- Output contract drift during migration.
- Shell/Python dual-implementation inconsistencies.
- Cross-platform path edge cases.
- Over-automation before behavior contracts are explicit.

## Open Questions
- Execution sequencing for remaining shell-business-logic migrations (especially experiment runner orchestration).
- Rollout timing for persistence and override contracts into writable user-facing config.

Post-v1 task links:
- `tasks/closed/024-postv1-shell-deprecation-strategy.md`
- `tasks/closed/025-postv1-shell-integration-model-decision.md`
- `tasks/closed/029-phase5-declutter-env-python-migration-slice1.md`
- `tasks/closed/030-postv1-pointer-only-declutter-and-centralized-render-artifacts.md`
- `tasks/closed/026-postv1-policy-defaults-vs-overrides-contract.md`
- `tasks/closed/027-postv1-mode-persistence-model.md`
- `tasks/closed/028-postv1-boundary-confidence-thresholds.md`
- `tasks/closed/031-phase6-experiment-runner-python-orchestration-slice1.md`
- `tasks/closed/031a-phase6-experiment-spec-parser-validator.md`
- `tasks/closed/031b-phase6-experiment-run-metadata-lifecycle.md`
- `tasks/closed/031c-phase6-experiment-execution-engine-parity.md`
- `tasks/closed/031d-phase6-experiment-report-rendering-parity.md`
- `tasks/closed/031e-phase6-experiment-runner-shell-wrapper-thin-delegation.md`
- `tasks/closed/032-postv1-uv-tool-entrypoints.md`
- `tasks/closed/033-stale-state-hunter-and-pruner.md`

## Next: Local Storage Lifecycle Follow-Ups
- Hub-and-spoke integration across **Environment** (Shells / Agents / IDEs) × **Technology** (`tasks/open/034-hub-and-spoke-integration.md`).
- Activation guardrail/warning when activating inside a non-project container directory (`~`, `~/Documents`, `~/Documents/Projects`).
- Live-project cache trimming (`uv cache prune` / shared vs. per-project `UV_CACHE_DIR` policy evaluation) and optional unification with `global_cache_analysis.py` under `declutter gc --global`.

## Future Seeds (Inception Only)
- **Rust implementation of `declutter-dev-local`** — motivation: performance (sub-millisecond shell activation, fast `gc` directory traversal, zero Python runtime dependency for non-Python repos).

## Exit Criteria Per Phase
- Every phase requires updated tests, updated docs, and rollback notes for user-facing behavior changes.

## Task Index / Traceability
- Active implementation tracking: `tasks/open/`
- Completed work: `tasks/closed/`
- Cross-phase planning governance: `tasks/closed/015-docs-task-sync-governance.md`
