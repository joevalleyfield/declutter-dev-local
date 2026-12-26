# Recommendation and Apply Contract v1

## Scope
Defines recommendation preview and apply behavior for:
- `scripts/recommend.sh`
- `scripts/declutter mode <mode> [path]`
- `scripts/declutter apply --mode <mode> [path]`

## Modes
Supported strictness values:
- `minimal`
- `aggressive`
- `zero`

Unknown mode:
- stderr: `error=unknown_mode:<value>`
- exit code: `1`

## Recommendation Output
Preview mode includes:
- `project`
- `mode`
- `technologies`
- `churn_summary`
- `recommendations[]` where each item includes:
  - `category`
  - `action`
  - `strictness`
  - `rationale`
  - `command`

Human mode emits key-value lines and recommendation rows.
JSON mode emits structured object.

## Apply Behavior
`recommend --apply` executes mapped actions in deterministic order.

Mapped actions v1:
1. `activate_profile` -> `scripts/declutter apply --mode <mode> <project>`
2. `run_audit_static` -> `scripts/audit-static.sh <project>`
3. `run_audit_dynamic` -> `scripts/audit-dynamic.sh <project> --command "python3 -c 'print(0)'"`

Apply result includes:
- `project`
- `mode`
- `actions[]` with `action`, `status`, `exit_code`, `stdout`, `stderr`

Exit code:
- `0` when all mapped actions succeed
- `1` when one or more mapped actions fail

## Safety and Rollback
- Preview-first remains default for mode flow.
- Apply runs only mapped scripts already present in repository.
- No destructive deletion operations are performed by apply v1.
- Rollback guidance is command-level: re-run with lower strictness mode and re-audit.

## Acceptance Tests
- Recommendation preview JSON schema test
- Mode preview JSON + apply-gated behavior test
- Recommendation apply execution test (actions list + success statuses)
- Wrapper audit static delegation test (`declutter audit` includes static summary)
