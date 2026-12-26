# Task: Phase 2 - Python Audit CLI Parity

## Summary
Implement `declutterctl env audit` with behavior aligned to the v1 audit contract and existing shell expectations.

## Description
This task delivers Python-owned audit behavior in support of Phase 2 and reduces shell implementation dependence for residual detection.

## Acceptance Criteria
- [x] Adds `declutterctl env audit` command surface.
- [x] Implements residual detection semantics matching agreed v1 contract.
- [x] Supports output modes required by downstream tasks (human + JSON if in scope). (human mode implemented; JSON deferred by contract note)
- [x] Preserves compatibility for existing shell workflows.
- [x] Updates docs and task links to reflect Python ownership.

## Implementation Notes
- Prefer shared library logic over command-specific duplication.
- Keep path handling deterministic and cross-platform aware.
- Defer dynamic monitoring internals unless explicitly included in scope.

## Testing
- [x] Passes contract tests from task 019.
- [x] Adds parity coverage versus current shell behavior.

## Related
- `docs/roadmap.md` (Phase 2)
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- `tasks/closed/019-phase2-audit-output-contract-v1.md`
- `tasks/closed/005-audit-dynamic-monitoring.md`
