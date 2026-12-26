# Git History Policy

## Churn profile
- Git reflogs and local metadata are high-write.
- Moving core Git object store is explicitly out-of-scope for this effort.

## Viable approaches
1. Keep all Git internals local in repo (default safe).
2. Experimental relocation of specific high-write metadata via advanced Git dir variables.

## Current recommended default
- Keep `.git` and `.jj` in project root.
- Treat reflog relocation as experimental and opt-in only with dedicated validation.

## Rollback
- Unset related env vars.
- Ensure repo points back to default internal paths.

## Validation checklist
- Commit, branch switch, rebase, stash operations remain correct.
- Reflog integrity verified.
- No tooling confusion across CLI/GUI clients.
