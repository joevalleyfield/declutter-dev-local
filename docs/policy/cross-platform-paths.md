# Cross-Platform Path Policy

## Base paths
- macOS: `~/Library/Caches/dev.local`
- Windows: `%LOCALAPPDATA%/dev.local`

## Structure
- `store/{tech}/`
- `state/{tech}/{slug}/`
- `build/{tech}/{slug}/`
- `history/{tech}/{slug}/`

## Slug convention
- `<project_name>_<hash8(abs_project_path)>`
- Human-readable plus collision resistance.

## Windows normalization
- Convert `/c/Users/...` to `C:/Users/...` when interacting with Node/tooling that expects drive syntax.
- Prefer forward slashes for Node compatibility.

## Safety
- Generated mappings must be explicit and reversible.
- No hidden runtime mutation of shell state outside generated artifacts.
