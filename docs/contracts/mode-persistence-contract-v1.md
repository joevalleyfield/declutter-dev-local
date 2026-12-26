# Mode Persistence Contract v1

## Scope
Defines how mode selection is resolved across CLI, session, and persisted configuration.

## Persistence Layers (Highest to Lowest)
1. CLI mode argument (`declutter mode <mode>` / `declutter apply --mode <mode>`)
2. Session mode (shell session-scoped env, e.g. exported variable)
3. Project persisted mode (future file under `.declutter` policy surface)
4. Default mode (`minimal`)

## Semantics
- CLI-provided mode applies only to current invocation.
- Session mode applies to subsequent commands in same shell/session.
- Project persisted mode applies when command runs inside that project and no higher layer overrides it.
- Default mode applies when no other layer provides a value.

## Storage
- Session: environment variable surface (no repo writes required).
- Project persisted mode: JSON key in policy override config (future implementation).

## Reset / Opt-Out
- CLI can bypass session/persisted mode by explicit mode flag.
- Session reset: unset session variable.
- Project reset: remove persisted mode key from override config.

## Auditing Fields
Commands that resolve mode should be able to report:
- `mode`
- `mode_source` (`cli|session|project|default`)
- `mode_resolution_chain` (ordered candidates considered)

## Compatibility
- Current mode preview behavior remains valid.
- Persistence rollout can start as report-only (show intended source chain) before full write semantics.
