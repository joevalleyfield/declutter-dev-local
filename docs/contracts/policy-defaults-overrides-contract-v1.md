# Policy Defaults vs Overrides Contract v1

## Scope
Defines precedence, schema, and conflict behavior for policy defaults and per-project overrides.

## Precedence Order (Highest to Lowest)
1. CLI flags (single command invocation)
2. Session state (active shell/session-scoped settings)
3. Project override file (`<project>/.declutter/policy.override.json`, future path)
4. Workspace default profile (`$DECLUTTER_BASE/workspaces/<slug>/defaults.json`, future path)
5. Built-in defaults (versioned product defaults)

## Override Schema (v1)
JSON object with:
- `version` (integer)
- `mode` (`minimal|aggressive|zero`, optional)
- `technologies` (array of tech IDs, optional)
- `rules` (object map of policy keys to values, optional)
- `updated_at` (ISO timestamp, optional)

Unknown keys:
- preserved for forward compatibility,
- ignored by current evaluator unless explicitly recognized.

## Conflict Resolution
- Higher-precedence source always wins.
- If two values exist at same precedence layer, last-writer wins for that layer.
- Invalid values at a higher layer do not silently shadow lower valid values:
  - evaluator reports validation error,
  - command exits non-zero when strict validation is enabled.

## Observability
Effective policy output should expose:
- `effective_mode`
- `effective_technologies`
- `policy_sources` (ordered source list consulted)
- `overrides_applied` (keys and source layer)
- `validation_warnings` (if any)

## Migration and Backward Compatibility
- Existing behavior remains defaults-first when no override sources are present.
- Initial rollout may implement read-only reporting before writable override surfaces are enabled.
- Contract version bumps required for breaking schema/precedence changes.
