# Task: Classification Engine

## Summary
Build rules-based classifier to categorize files as ephemeral, artifact, per-machine, or global cache

## Description
Implement Phase 2 of `docs/roadmap.md`: classification engine that applies rules to categorize discovered files.

From `docs/roadmap.md` and `docs/vision.md`:
> If rebuildable from lockfile → ephemeral
> If high-write + high-size → churn candidate
> If tool documentation says removable → ephemeral
> If in `.gitignore` → likely ephemeral

## Acceptance Criteria
- [x] Script classifies files: `./scripts/classify.sh <path>`
- [x] Applies classification rules in priority order
- [x] Handles multiple technologies: Python, Node, Rust, Go
- [x] Outputs classification per file with rationale
- [x] Generates summary by category
- [x] JSON report format for downstream use
- [x] Extensible rule system (add new rules without code changes)

## Implementation Notes
- Classification rules (priority order):
  1. In `.gitignore` → likely ephemeral
  2. Matches known ephemeral patterns (`__pycache__`, `node_modules`, `dist/`)
  3. Rebuildable from lockfile (check for `requirements.txt`, `package.json`, `Cargo.toml`)
  4. High write frequency (from dynamic audit)
  5. Default: artifact (assume syncable unless proven otherwise)

- Output format:
  ```json
  {
    "path": "relative/path",
    "category": "ephemeral",
    "reason": "matches known pattern: __pycache__",
    "confidence": 0.95
  }
  ```

- Known patterns per tech:
  - Python: `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.hatchling`
  - Node: `node_modules`, `.pnpm-store`, `.npm`, `.yarn/cache`, `.next`, `dist`, `build`
  - Rust: `target/`, `.cargo/registry`
  - Go: `pkg/mod`, `.cache`

## Testing
```bash
# Classify current project
./scripts/classify.sh .

# Check Python-specific files
./scripts/classify.sh . | grep -A3 "python"

# Verify JSON output
cat .declutter/classify-*.json | jq '.summary'
```

Current implementation:
- Python engine: `src/declutter_dev_local/classification.py`
- Rules contract file: `docs/contracts/classification-rules-v1.json`
- Shell entrypoint: `scripts/classify.sh`
- Output report path: `.declutter/classify-{timestamp}.json`

## Related
- `docs/roadmap.md` (Phase 2: Audit & Classification)
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- Depends on: audit-static-scan (file list), audit-dynamic-monitoring (write frequency)
- Used by: recommendations engine
