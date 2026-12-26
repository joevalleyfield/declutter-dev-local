# Env Exports Contract v1

## Scope
This contract defines `declutterctl env exports` behavior for invocation, output format, ordering, and error semantics.

## Command Surface
```bash
declutterctl env exports [project] [tech...]
```

## Supported Technologies
- `python`
- `python-all`
- `node`
- `rust`
- `tmp`
- `all` (alias for `python-all node rust tmp`)

## Invocation and Argument Rules
1. If no positional args are provided, use `project="."` and `tech=["python"]`.
2. If the first positional arg is a supported technology, treat all positional args as `tech...` and use `project="."`.
3. Otherwise, treat the first positional arg as `project` and remaining positional args as `tech...`.
4. If `tech...` is omitted after an explicit project, default to `tech=["python"]`.
5. Duplicate technologies are de-duplicated while preserving first occurrence order.
6. `all` expands in-place to `python-all node rust tmp` before de-duplication.

## Output Format
- Output is shell `export` statements, one per line.
- Every value is double-quoted.
- Base exports are emitted first, always in this order:
  1. `DECLUTTER_PROJECT_ROOT`
  2. `DECLUTTER_SLUG`
  3. `DECLUTTER_BASE`
  4. `DECLUTTER_ROOT`
- Technology-specific exports follow in resolved tech order.
- A single blank line is emitted after each technology block.
- Output ends with a trailing newline.

## Technology Blocks
### `python`
1. `PYTHONPYCACHEPREFIX`
2. `PIP_CACHE_DIR`
3. `UV_CACHE_DIR`
4. `UV_PROJECT_ENVIRONMENT`

### `python-all`
1. `XDG_CACHE_HOME`
2. `XDG_STATE_HOME`
3. `XDG_DATA_HOME`
4. blank line
5. all `python` exports (same order)
6. `PYTEST_ADDOPTS`
7. `MYPY_CACHE_DIR`
8. `RUFF_CACHE_DIR`

### `node`
1. `npm_config_cache`
2. `npm_config_tmp`
3. `npm_config_userconfig`

### `rust`
1. `CARGO_TARGET_DIR`
2. `CARGO_HOME`

### `tmp`
1. `TMPDIR`

## Error Semantics
- Unknown technology: print `error=unknown_technology:<value>` to stderr and exit code `2`.
- Invalid project path (cannot resolve): print shell/path error context to stderr and exit non-zero.
- No partial output guarantees on error.

## Compatibility Notes
- v1 targets parity with `scripts/declutter-env.sh exports` for successful invocations.
- Intentional correction in v1 parsing:
  - `exports <project> <unknown-tech>` must be treated as unknown technology (exit `2`), not reinterpreted as a project path.
- Existing shell UX remains supported; this contract governs Python ownership and parity tests.

## Determinism Requirements
- For identical inputs and environment, output must be byte-for-byte stable.
- Ordering and whitespace are part of the contract.
