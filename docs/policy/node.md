# Node Policy

## Churn profile
- `node_modules/` high file-count and sync overhead.
- Build outputs: `dist/`, `.next/`, framework-specific caches.
- Package manager caches: npm/pnpm/yarn (already global-capable).

## Viable approaches
1. Yarn PnP (`nodeLinker: pnp`) to eliminate `node_modules`.
2. Externalized `node_modules` + symlink from project root.
3. Keep local `node_modules` but exclude from sync scope.

## Current recommended default
- Prefer **PnP where ecosystem compatibility is acceptable**.
- Else use **externalized `node_modules` symlink** to local declutter base.
- Always move package manager caches to OS-local cache paths.

## Rollback
- Remove symlink, reinstall dependencies in project root.
- Revert generated shell/env integration artifacts.

## Validation checklist
- Install succeeds from lockfile.
- Test/lint/build commands resolve modules correctly.
- Editor/LSP sees dependencies.
- Cloud sync write volume materially reduced.
