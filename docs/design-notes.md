# Design Notes

## Why this exists
Cloud-mounted project roots (e.g., iCloud/OneDrive) suffer from poor performance when dependency managers and build systems generate frequent writes.

## Strategy
- Keep the project tree as the canonical source and collaboration surface.
- Shift churn to local non-cloud paths under a stable declutter taxonomy.

## Open Questions
- Node strategy default: symlinked `node_modules` vs Yarn PnP-first.
- Git reflog redirection risk profile across tooling.
- Cross-shell activation model (direnv vs explicit sync command).

## Windows Pathing
Normalize `/c/Users/...` into `C:/Users/...` for Node/tool compatibility.
