# Task: Shell Integration - CLI Wrapper

## Summary
Build `declutter` CLI wrapper for audit and experiment commands

## Description
Implement Phase 1 and Phase 4 integration CLI work: preserve shell compatibility while exposing user-facing commands for audit and experiment operations.

From `docs/roadmap.md`:
```bash
declutter audit .              # Full audit
declutter audit --watch .      # Dynamic monitoring
declutter experiment run node-symlink  # Run specific experiment
declutter report .             # Generate JSON report
```

## Acceptance Criteria
- [x] CLI script at `scripts/declutter` (executable)
- [x] Subcommands: `audit`, `experiment`, `report`, `classify`, `apply`
- [x] Adds `mode` subcommand for project-level mode preview/apply entrypoint.
- [x] `audit` command delegates to audit-static and audit-dynamic scripts
- [x] `experiment` command delegates to experiment-runner
- [x] `report` command generates summary report
- [x] `apply` command applies recommendations
- [x] `--help` shows usage for all commands
- [x] Exit codes: 0 for success, 1 for errors
- [x] Works from any project root

## Command Structure
```bash
# Audit commands
declutter audit [path]              # Run full audit (static + dynamic)
declutter audit --static [path]     # Static scan only
declutter audit --watch [path]      # Dynamic monitoring
declutter audit --json [path]       # Output as JSON

# Experiment commands
declutter experiment list           # List available experiments
declutter experiment run {name}     # Run experiment
declutter experiment report {id}    # View experiment results

# Classification
declutter classify [path]           # Classify files in path
declutter classify --json [path]    # Output as JSON

# Reporting
declutter report [path]             # Generate summary report
declutter trends [path]             # Show historical trends

# Recommendations
declutter apply [path]              # Apply recommendations
declutter apply --strict [level]    # Apply with strictness level
```

## Implementation Notes
- Wrapper script that delegates to underlying scripts
- Path resolution: use absolute path for consistency
- Output formatting: JSON vs human-readable
- Error handling: graceful failures with helpful messages
- Current implementation status:
  - `scripts/declutter` now exists and is executable.
  - `experiment` delegates directly to `scripts/experiment-runner.sh`.
  - `audit` delegates to `scripts/audit-static.sh` and `scripts/audit-dynamic.sh`, with residual audit compatibility in default mode.
  - `classify` and `report` provide lightweight shell-first outputs pending Phase 2/4 contract hardening.
  - `apply` maps mode presets to existing `declutter-env.sh apply` technology sets.

## Testing
```bash
# Test CLI
./scripts/declutter --help
./scripts/declutter audit .
./scripts/declutter experiment list

# Verify output
./scripts/declutter audit . --json | jq .
```

## Related
- `docs/roadmap.md` (Phase 1: Shell-to-Python Parity Core)
- `docs/roadmap.md` (Phase 4: Recommendations & Apply Flows)
- `tasks/closed/011-phase1-python-env-parity-program.md`
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
- Depends on: audit scripts, experiment-runner
- User-facing interface for all other components
