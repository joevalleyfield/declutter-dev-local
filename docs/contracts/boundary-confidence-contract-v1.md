# Boundary Confidence Contract v1

## Scope
Defines confidence bands, corresponding UX actions, telemetry fields, and threshold edge expectations for project-boundary resolution.

## Confidence Bands and Actions
- `high` (`confidence >= 0.90`)
  - action: `auto_accept`
  - confirmation required: `false`
- `medium` (`0.75 <= confidence < 0.90`)
  - action: `accept_with_notice`
  - confirmation required: `false`
- `low` (`0.60 <= confidence < 0.75`)
  - action: `confirm_before_apply`
  - confirmation required: `true`
- `very_low` (`confidence < 0.60`)
  - action: `require_explicit_path`
  - confirmation required: `true`

## Prompt / Confirmation Behavior
- Preview mode (`declutter mode <mode> [path]`):
  - always returns boundary policy fields in output.
- Apply mode (future enablement):
  - `low`: explicit user confirmation required before apply.
  - `very_low`: explicit project path required; do not apply without it.

## Output / Telemetry Fields
Mode output includes:
- `confidence`
- `confidence_band`
- `boundary_action`
- `requires_confirmation`
- `boundary_message`
- `rationale`
- `boundary_path`

These fields are contract-stable and intended for logs/automation decisions.

## Threshold Edge Cases
- `0.90` -> `high`
- `0.75` -> `medium`
- `0.60` -> `low`
- `0.59` -> `very_low`
