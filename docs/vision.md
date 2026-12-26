# Vision

## Problem Statement
Cloud-synced project roots degrade when high-churn development tools write transient artifacts directly into repositories. This creates sync noise, performance drag, and recurring manual cleanup.

## North Star
A developer can run normal install/build/test workflows while their project root remains source-centric and auditable, with transient writes automatically routed to safe local storage.

## Principles
- Source-first roots: repository directories should prioritize source, config, and versioned artifacts.
- Evidence over preference: defaults should be backed by measured experiment outcomes.
- Reversible policies: each recommendation needs rollback and validation steps.
- Minimal operational burden: daily usage should be one command or shell hook behavior.
- Cross-platform realism: path models must work for macOS and Windows-centric toolchains.

## Taxonomy (Concise)
- Ephemeral: rebuildable outputs/caches that should not live in synced roots.
- Artifact: reproducibility-critical files intended to stay in repos.
- Per-machine: local-but-project-specific state that should be externalized when possible.
- Global cache: cross-project caches, preferably in OS-native cache locations.
- Per-machine state: identity/security local state managed outside project policy.

## Product Boundaries
- In scope:
  - Per-project environment routing and activation.
  - Residual audit and policy verification workflows.
  - Experiment-driven policy selection.
- Out of scope:
  - Replacing package managers/build systems.
  - Enforcing organization-wide compliance policy.
  - Perfect zero-write guarantees for every third-party tool.

## Non-Goals
- No requirement to eliminate every local transient write on day one.
- No platform abstraction that hides all OS-specific behavior.
- No unstable automation that sacrifices observability for convenience.

## Success Criteria
- Developers can reliably achieve `residual=none` in normal workflows.
- Policy defaults are documented with experiment-backed rationale.
- Shell workflows remain stable while Python ownership expands.
- Migration reduces shell implementation complexity without feature regression.

## Decision Heuristics
- Prefer compatibility-preserving migration over large rewrites.
- If policy and implementation disagree, update one immediately; do not drift.
- Promote defaults only after validation checklists pass in sandbox and real repos.
