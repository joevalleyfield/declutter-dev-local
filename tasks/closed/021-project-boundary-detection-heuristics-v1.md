# Task: Project Boundary Detection Heuristics v1

## Summary
Define and implement deterministic project-boundary detection for mode-driven operations.

## Description
Create a boundary resolver that can determine project scope with explainable rationale, enabling project-level mode commands without requiring explicit paths in common workflows.

## Acceptance Criteria
- [x] Implements boundary resolution heuristic order from roadmap:
  1. explicit path
  2. VCS root (`.git`)
  3. workspace markers (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`)
  4. current-directory fallback for contextless invocation (v1 baseline)
- [x] Enforces guardrails for nested repo boundaries and root expansion limits.
- [x] Returns machine-readable result with `boundary_path`, `confidence`, and `rationale`.
- [x] Adds tests for nested repos and explicit override behavior.

## Implementation Notes
- Start as a Python library module (no shell-only implementation).
- Keep confidence scoring simple and deterministic in v1.
- Prefer additive heuristics over hidden fallback behavior.
- Implementation: `src/declutter_dev_local/project_boundary.py`
- Tests: `tests/test_project_boundary.py`

## Related
- `docs/roadmap.md` (Product Direction: Mode-Driven Project Operation)
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
- `tasks/closed/022-mode-command-contract-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
