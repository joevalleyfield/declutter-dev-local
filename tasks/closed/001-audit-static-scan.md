# Task: Audit Static Scan

## Summary
Build static file discovery to compare `git ls-files` vs working tree and identify untracked clutter

## Description
Implement Phase 2 of `docs/roadmap.md`: a static scan that identifies clutter by comparing tracked vs untracked files in a project root.

From `docs/roadmap.md` and `docs/vision.md`:
> Compare `git ls-files` vs `find . -type f` (excluding `.git`)
> Identify untracked files, count, sizes
> Track file modification frequencies over time

## Acceptance Criteria
- [x] Script runs from any project root with `./scripts/audit-static.sh <path>`
- [x] Outputs list of untracked files with sizes
- [x] Outputs summary: total file count, total size, breakdown by extension
- [x] Generates JSON report at `.declutter/audit-static-{timestamp}.json`
- [x] Handles edge cases: symlinks, permission errors, special characters
- [x] Returns exit code 0 even if clutter found (informational only)

## Implementation Notes
- Use `git ls-files` for tracked files
- Use `find . -type f ! -path "./.git/*"` for all files
- Use `stat` or `ls -l` for file sizes
- Output format: tab-separated for easy parsing
- JSON schema for report:
  ```json
  {
    "timestamp": "ISO8601",
    "path": "/absolute/project/path",
    "tracked_count": 0,
    "tracked_size_bytes": 0,
    "untracked_count": 0,
    "untracked_size_bytes": 0,
    "files": [
      {"path": "relative/path", "size_bytes": 0, "extension": ".txt"}
    ]
  }
  ```

Current implementation:
- Python implementation: `src/declutter_dev_local/static_audit.py`
- Shell entrypoint: `scripts/audit-static.sh`
- Summary output includes tracked/untracked counts and extension breakdown.
- JSON report is always written to `.declutter/audit-static-{timestamp}.json`.

## Testing
```bash
# Run on current project
./scripts/audit-static.sh .

# Verify JSON output
cat .declutter/audit-static-*.json | jq .

# Check summary output
./scripts/audit-static.sh . | grep -E "^(Total|Untracked):"
```

## Related
- `docs/roadmap.md` (Phase 2: Audit & Classification)
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- Followed by: `classify.sh` (classification engine)
- Precedes: `audit-dynamic.sh` (dynamic monitoring)
