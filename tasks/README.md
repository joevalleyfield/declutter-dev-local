# Tasks Directory

Organizes work into three categories:

- **feature** — New functionality development
- **fix** — Bug reports and repairs
- **planning** — Design docs, experiments, research

## Using Templates

Each task type has a template in `templates/`:
- `feature.md` — For new features
- `fix.md` — For bugs
- `planning.md` — For design/planning tasks

### To create a task:

```bash
# Copy template to tasks/open with a descriptive name
cp tasks/templates/feature.md tasks/open/new-feature-name.md

# Edit the file with details
# When ready, move to tracking (future)
mv tasks/open/new-feature-name.md tasks/
```

## Task Lifecycle

1. **Open** — `tasks/open/` — Drafting/active work
2. **In Progress** — Work in progress
3. **Review** — Awaiting feedback
4. **Done** — Completed (archive or reference)

## Linking to Planning Docs

Tasks should reference:
- `docs/roadmap.md` for phase ownership and delivery sequencing.
- `docs/vision.md` for enduring intent and decision principles.
- `docs/policy/*.md` when task behavior is policy-constrained.

## Examples

### Feature Task
`tasks/open/audit-static-scan.md` — Static file discovery

### Planning Task
`tasks/open/experiment-node-pnp-symlink.md` — Design Node comparison experiment

### Fix Task
`tasks/open/symlink-breakage-detection.md` — Detect broken symlinks
