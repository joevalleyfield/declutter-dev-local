# Task: Experiment Runner Infrastructure

## Summary
Build experiment orchestration framework to run, track, and report on experiments

## Description
Implement Phase 2.3 infrastructure: experiment runner that orchestrates experiment runs and captures metrics.

From `docs/plan/masterplan.md`:
> `scripts/experiment-runner.sh run {experiment-name}`
> `scripts/experiment-runner.sh list` — Available experiments
> `scripts/experiment-runner.sh report {id}` — Generate report

## Acceptance Criteria
- [x] Command: `./scripts/experiment-runner.sh run {name}` executes experiment
- [x] Command: `./scripts/experiment-runner.sh list` shows available experiments
- [x] Command: `./scripts/experiment-runner.sh report {id}` generates report
- [x] Experiments stored in `docs/experiments/` with `.exp` metadata
- [x] Results stored in `.declutter/experiments/{exp-id}/`
- [x] Captures metrics: install_time, file_count (before/after/new)
- [ ] Captures metrics: file_writes, bytes_written (deferred to Python integration)
- [x] Generates JSON and markdown reports
- [x] Supports dry-run mode: `--dry-run`

## Implementation Notes
- Experiment metadata format (`.exp` file):
  ```yaml
  name: node-pnp-vs-symlink
  version: "1.0"
  category: node
  description: Compare Yarn PnP vs externalized symlink
  setup:
    - yarn config set nodeLinker pnp
    - mkdir node_modules_external
  steps:
    - command: "yarn install"
      metrics: ["install_time", "file_writes"]
    - command: "pytest"
      metrics: ["file_writes"]
  ```

- Results schema:
  ```json
  {
    "experiment_id": "node-pnp-vs-symlink-20260327-064902",
    "started_at": "ISO8601",
    "completed_at": "ISO8601",
    "status": "completed",
    "file_count_before": 1000,
    "file_count_after": 1234,
    "new_files_count": 234,
    "metrics": {
      "install_time_seconds": 12.5,
      "file_writes_count": 1234,
      "bytes_written": 567890
    },
    "notes": "..."
  }
  ```

## Testing
```bash
# List experiments
./scripts/experiment-runner.sh list

# Run experiment
./scripts/experiment-runner.sh run node-symlink-vs-pnp

# Generate report
./scripts/experiment-runner.sh report node-symlink-vs-pnp-20260327-064902
```

## Related
- Phase 2.3 in `docs/plan/masterplan.md`
- Used by: all experiment tasks
- Precedes: evidence-to-policy loop
