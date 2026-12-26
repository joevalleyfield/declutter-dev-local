# Task: Post-v1 - Shell Integration Model Decision

## Summary
Decide long-term shell integration model: direct eval, generated artifacts, or hook-centric approach.

## Description
Run decision analysis and select the preferred shell integration model with explicit tradeoffs and migration implications. The decision must include enforcement guidance for future changes.

## Execution Snapshot (2026-04-04)
- Decision recorded: `docs/plan/shell-integration-model-decision-2026-04-04.md`
- Selected model:
  - primary: generated artifacts + pointer (`workspace.env` + centralized env artifacts)
  - fallback: direct eval generation path for compatibility
- Enforcement rules and exception process documented.

## Acceptance Criteria
- [x] Defines evaluation criteria (security, UX, portability, observability, maintenance cost).
- [x] Compares direct eval vs generated artifacts vs hook strategy.
- [x] Recommends a primary model and fallback model.
- [x] Documents required implementation changes for selected model.
- [x] Defines which existing shell entrypoints are retained as compatibility wrappers under the selected model.
- [x] Defines disallowed future patterns (for example, introducing new shell business logic in wrappers).
- [x] Defines exception process for temporary shell-side implementations.
- [x] Aligns with migration scorecard and checkpoint schedule from task 024.

## Related
- `docs/roadmap.md` (Open Questions)
- `tasks/closed/024-postv1-shell-deprecation-strategy.md`
- `tasks/closed/030-postv1-pointer-only-declutter-and-centralized-render-artifacts.md`
