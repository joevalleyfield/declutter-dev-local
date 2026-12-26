# Task: Global Cache Analysis

## Summary
Analyze and document global package manager caches for potential optimization

## Description
Implement global cache analysis: identify, measure, and recommend policies for cross-project caches.

From `docs/roadmap.md` and policy direction:
> Global caches (machine-level, sync across machines if possible):
> - `~/.npm/_cacache`, `~/.cache/pip`, `~/.pnpm-store`
> - `~/.cache/yarn`, `~/.cargo/registry/cache`, `go/pkg/mod/cache`
> - Measure hit rates, cache effectiveness by package frequency
> - GC policies: retention windows (30/60/90 days)

## Acceptance Criteria
- [x] Detects all global cache locations for installed package managers
- [x] Measures cache size, age, and usage frequency
- [x] Calculates rebuild time impact with/without cache
- [x] Recommends GC policies per cache (30/60/90 day retention)
- [x] Documents cross-machine sync tradeoffs
- [x] Generates cache management script

## Cache Locations to Detect
- npm: `~/.npm/_cacache`
- pip: `~/.cache/pip` or `~/.local/share/pip`
- yarn: `~/.cache/yarn`
- pnpm: `~/.pnpm-store`
- cargo: `~/.cargo/registry/cache`
- go: `go/pkg/mod/cache`
- cargo: `~/.cargo/registry/src`

## Metrics to Capture
- `cache_size_bytes`
- `file_count`
- `last_accessed` (per package)
- `rebuild_time_without_cache`
- `bandwidth_with_sync`

## Output
Markdown report with:
- Cache inventory by package manager
- Size and age breakdown
- Rebuild time estimates
- GC recommendations per cache
- Sync policy recommendations

Current implementation:
- Python analyzer: `src/declutter_dev_local/global_cache_analysis.py`
- Shell entrypoint: `scripts/analyze-global-caches.sh`
- Markdown output: `~/.declutter/global-caches-report.md` (or `--home <path>/.declutter/...`)
- GC script output: `~/.declutter/global-cache-gc.sh`

## Testing
```bash
# Analyze global caches
./scripts/analyze-global-caches.sh

# View report
cat .declutter/global-caches-report.md

# Generate GC script
./scripts/analyze-global-caches.sh --gc-script
```

## Related
- `docs/roadmap.md` (Phase 2: Audit & Classification)
- `tasks/closed/012-phase2-audit-classification-data-contract.md`
- Informs: cache routing experiments
- Global cache sync policy decision
