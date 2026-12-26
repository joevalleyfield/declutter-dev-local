# Audit Output Contract v1

## Scope
This contract defines `declutterctl env audit` behavior for output format, exit codes, normalization, and compatibility with current shell audit behavior.

## Command Surface
```bash
declutterctl env audit [project]
```

- Default project: `.`
- Project is resolved to an absolute path before scanning.

## Detection Model
Audit scans for residual transient directories under project root using these directory patterns:
- `*/__pycache__`
- `*/.pytest_cache`
- `*/.mypy_cache`
- `*/.ruff_cache`
- `*/.venv`
- `*/venv`
- `*/node_modules`
- `*/dist`
- `*/build`
- `*/target`
- `*/.cache`
- `*/.npm-cache`
- `*/.uv-cache`

Matches are emitted in pattern-list order. Within each pattern bucket, matches are sorted lexicographically.

## Human Output Contract
- For each match, emit one line:
  - `residual=<absolute-path>`
- If no matches, emit exactly:
  - `residual=none`
- Output ends with trailing newline.

## JSON Output Contract (v1 schema)
When JSON output mode is enabled in a future-compatible implementation, emit:
```json
{
  "schema_version": 1,
  "project_root": "/absolute/path",
  "residual": [
    "/absolute/path/.pytest_cache",
    "/absolute/path/src/__pycache__"
  ],
  "residual_count": 2,
  "status": "residual_found"
}
```

Field requirements:
- `schema_version`: integer, always `1`
- `project_root`: absolute path string
- `residual`: array of absolute path strings in contract output order
- `residual_count`: integer equal to `len(residual)`
- `status`: `"clean"` or `"residual_found"`

## Exit Codes
- `0`: no residual directories found (`residual=none`)
- `1`: one or more residual directories found
- non-zero (`>1`): command/config/runtime error (e.g., invalid project path)

## Normalization Rules
- Paths are emitted as absolute filesystem paths.
- Path separators follow host OS conventions.
- No trailing slash normalization is applied to residual entries.

## Compatibility Notes
- v1 behavior targets parity with `scripts/declutter-env.sh audit` for detection patterns, output lines, and exit behavior.
- Any pattern additions/removals require contract version update or explicit compatibility note.

## Versioning Policy
- Additive JSON fields may be introduced without schema bump if existing fields and semantics remain unchanged.
- Breaking changes to required fields, status values, or exit semantics require `schema_version` increment.
