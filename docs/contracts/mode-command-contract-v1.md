# Mode Command Contract v1

## Scope
This contract defines `declutter mode <name> [path]` behavior for mode validation, boundary resolution output, recommendation preview payloads, and safety behavior.

## Command Forms
```bash
declutter mode <mode> [path]
declutter mode <mode> [path] --json
declutter mode <mode> [path] --apply
```

## Mode Values
Supported values:
- `minimal`
- `aggressive`
- `zero`

Unknown mode behavior:
- stderr: `error=unknown_mode:<value>`
- exit code: `1`

## Boundary Resolution Output
All successful responses include:
- `mode`
- `boundary_path`
- `confidence` (0.0 to 1.0)
- `rationale` (short deterministic explanation)
- `recommendation_preview`

Boundary heuristic order:
1. explicit path argument
2. VCS root (`.git`)
3. workspace markers (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`)
4. current directory fallback

Guardrails:
- Do not auto-expand above home directory when scanning ancestors.
- Keep nested-repo boundary behavior deterministic (nearest VCS root wins).

## Safety Rails
Default behavior is preview-only.

`--apply` behavior in v1:
- apply execution is intentionally gated (not enabled)
- stderr: `error=mode_apply_not_enabled`
- exit code: `1`

## Output Formats
Human output is key-value line oriented.

JSON output schema (v1):
```json
{
  "mode": "minimal",
  "boundary_path": "/abs/path",
  "confidence": 0.95,
  "rationale": "detected git root from current directory",
  "recommendation_preview": {
    "project": "/abs/path",
    "mode": "minimal",
    "technologies": ["python"],
    "recommendations": [
      {
        "category": "env",
        "action": "activate_profile",
        "strictness": "minimal",
        "command": "eval \"$(scripts/declutter-env.sh activate . python)\""
      }
    ]
  }
}
```
