# Task: Recommendations Engine

## Summary
Build recommendations engine that suggests decluttering strategies per project

## Description
Create recommendations engine that analyzes project and suggests optimal decluttering approach based on detected technologies and churn patterns.

From `docs/roadmap.md` and `docs/vision.md`:
> Per-project suggestions:
> - Based on detected tech stack
> - Configurable strictness levels: minimal, aggressive, zero
> - One-click adoption of recommendations

## Acceptance Criteria
- [x] Analyzes project for technology stack (Python, Node, Rust, Go)
- [x] Accepts resolved project-boundary input from mode flow.
- [x] Detects current churn patterns from classification/audit-derived signals.
- [x] Generates recommendations based on policy docs
- [x] Supports strictness levels: minimal, aggressive, zero
- [x] Provides one-click apply for recommendations
- [x] JSON output for programmatic use
- [x] Human-readable report with explanations

## Recommendation Logic
```python
def recommend(project_path):
    techs = detect_technologies(project_path)
    churn = analyze_churn(project_path)
    
    if 'python' in techs:
        if churn.venv_size > 100MB:
            recommend_external_venv()
        if churn.pycache_writes > 1000/hr:
            recommend_cache_routing()
    
    if 'node' in techs:
        if churn.node_modules_size > 500MB:
            recommend_pnp_or_symlink()
        if churn.cache_writes > 100/hr:
            recommend_cache_routing()
```

## Strictness Levels
- **minimal**: Only move obvious churn (pycache, node_modules/.cache)
- **aggressive**: Externalize venv, node_modules
- **zero**: Maximize decluttering, symlink everything possible

## Output Format
```json
{
  "project": "/path/to/repo",
  "technologies": ["python", "node"],
  "churn_summary": {
    "total_untracked_files": 1234,
    "total_size_mb": 456.7,
    "by_category": {
      "ephemeral": 890,
      "per_machine": 344
    }
  },
  "recommendations": [
    {
      "category": "python",
      "action": "externalize_venv",
      "rationale": "venv size exceeds 100MB threshold",
      "strictness": "aggressive",
      "command": "eval \"$(scripts/declutter-env.sh activate . python)\""
    }
  ]
}
```

## Testing
```bash
# Generate recommendations
./scripts/recommend.sh .

# Apply recommendations
./scripts/recommend.sh . --apply

# Apply with strictness
./scripts/recommend.sh . --strict aggressive
```

## Related
- `docs/roadmap.md` (Phase 4: Recommendations & Apply Flows)
- `tasks/closed/014-phase4-recommendation-apply-product-contract.md`
- `tasks/closed/021-project-boundary-detection-heuristics-v1.md`
- `tasks/closed/023-mode-cli-project-level-preview.md`
- Depends on: classification engine, audit scripts
- Used by: shell CLI wrapper

## Current Implementation
- Python engine: `src/declutter_dev_local/recommendations.py`
- Shell entrypoint: `scripts/recommend.sh`
- Mode integration: `src/declutter_dev_local/mode.py` via `scripts/declutter mode ...`
