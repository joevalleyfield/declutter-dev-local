# Declutter In Your Shell

This document defines the primary user-facing product of this repo.

## Product Contract
- Input: a project root path.
- Action: activate declutter environment variables for selected technologies in that project.
- Outcome: transient/cache/build files are routed outside the project root.
- Verification: project-root audit reports `residual=none`.

## When To Use
- At the start of a shell session for a project, before install/build/test/tool commands.
- Again for each new shell/tab/terminal session.

## Where To Use
- Run commands from the project root directory you want to protect.

## Why Use It
- Prevent cloud-sync churn from transient artifacts.
- Keep repos clean and stable.
- Reduce manual cleanup work.
- Keep uv-managed Python environments out of dotfolders that macOS/iCloud may mark hidden.

## Standard Workflow
```bash
# 1) inspect mapping
declutter-env exports . python

# 2) activate Python-minimal profile for this shell session
#    (also writes $DECLUTTER_ROOT/provenance.json for future gc)
eval "$(declutter-env activate . python)"

# 3) run normal dev commands
# (example)
python3 -c "print('workload here')"

# 4) verify no transient residue in project root
declutter-env audit .

# 5) periodically scan and prune orphaned dev.local state
declutter gc
declutter gc --prune
```

Technology composition examples:

```bash
# Python + Node
eval "$(declutter-env activate . python node)"

# Explicit full/greedy alias (legacy default behavior)
eval "$(declutter-env activate . all)"
```

## Supporting Commands
- `declutter-env shell-hook zsh --install`: install or update the managed shell hook.
- `declutter-env render . python --target all`: render workspace pointer and spoke adapters.
- `declutter-env exec -- <command...>`: run any command under declutter env without shell `eval`.
