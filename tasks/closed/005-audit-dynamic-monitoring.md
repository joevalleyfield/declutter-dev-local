# Task: Audit Dynamic Monitoring

## Summary
Build dynamic filesystem monitoring to track writes during common operations

## Description
Implement Phase 2 dynamic monitoring: watch filesystem events during install/build/test to capture where clutter is written in real-time.

From `docs/roadmap.md` and `docs/vision.md`:
> Filesystem event monitoring (`inotify`/`fsevent`) during common operations
> Log write locations, frequencies, file extensions

## Acceptance Criteria
- [x] Script runs during command execution: `./scripts/audit-dynamic.sh --command "<cmd>"`
- [x] Detects file creation, modification, deletion events
- [x] Logs to `.declutter/audit-dynamic-{timestamp}.json`
- [x] Filters out .git and .declutter directories
- [x] Reports: files written, total bytes, per-command breakdown
- [x] Works on both macOS (fsevent) and Linux (inotify)
- [x] Graceful cleanup on interrupt (Ctrl+C)

## Implementation Notes
- Use `fsmonitor` or watch library for cross-platform
- Track: filepath, event type (create/modify/delete), timestamp, size delta
- JSON schema:
  ```json
  {
    "timestamp": "ISO8601",
    "command": "pip install -r requirements.txt",
    "events": [
      {"path": "__pycache__/demo.cpython-311.pyc", "type": "create", "size": 1024, "timestamp": "ISO8601"}
    ],
    "summary": {
      "total_events": 42,
      "files_created": 35,
      "files_modified": 5,
      "files_deleted": 2,
      "total_bytes": 123456
    }
  }
  ```
- Exit code 0 always (informational)

Current implementation:
- Python monitor: `src/declutter_dev_local/dynamic_audit.py`
- Shell entrypoint: `scripts/audit-dynamic.sh`
- Wrapper integration: `scripts/declutter audit --command "<cmd>"` and `--watch`
- Implementation uses cross-platform polling snapshots (portable baseline) rather than OS-specific event APIs in v1.

## Testing
```bash
# Monitor pip install
./scripts/audit-dynamic.sh --command "pip install requests"

# Check results
cat .declutter/audit-dynamic-*.json | jq '.summary'

# Verify JSON is valid and parseable
```

## Related
- `docs/roadmap.md` (Phase 2: Audit & Classification)
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- Depends on: audit-static-scan (for baseline comparison)
- Followed by: classification engine
