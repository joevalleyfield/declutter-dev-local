# Task: Cross-Platform Path Handling

## Summary
Test path normalization behavior across macOS and Windows tools

## Description
Implement Phase 3 cross-platform experiment: verify path handling edge cases.

From `docs/roadmap.md` and `docs/vision.md`:
> Cross-Platform
> - Path normalization edge cases
> - Forward/backward slash handling in tools
> - Windows vs macOS behavior differences

## Acceptance Criteria
- [x] Test forward slash paths on macOS
- [x] Test forward slash paths on Windows (WSL/Cygwin if available)
- [x] Test backward slash paths on Windows
- [x] Test path with spaces and special characters
- [x] Test Windows drive conversion (`/c/Users/...` → `C:/Users/...`)
- [x] Document which tools handle which formats correctly
- [x] Generate path normalization guide

## Test Cases
1. Forward slash: `/Users/dev/project/.cache/dev.local/store/python`
2. Backward slash: `C:\Users\dev\project\.cache\dev.local\store\python`
3. Drive conversion: `/c/Users/dev/project` → `C:/Users/dev/project`
4. Paths with spaces: `/Users/dev/my project/.cache/...`
5. Paths with special chars: `/Users/dev/project@v1/.cache/...`

## Tools to Test
- Node.js (`path.resolve`, `path.join`)
- Python (`pathlib`, `os.path`)
- Shell scripts
- Package managers (npm, pip, yarn)
- Build tools

## Expected Output
Markdown report in `docs/experiments/cross-platform-paths.md` with:
- Path format compatibility matrix per tool
- Conversion function implementations
- Recommended path format (forward slash for Node, native for others)
- Edge case handling guide

## Testing
```bash
# Run path tests
./scripts/test-paths.sh

# Cross-platform test (if Windows available)
./scripts/test-paths.sh --platform windows
```

## Related
- `docs/roadmap.md` (Phase 3: Experiment System Maturation)
- `tasks/closed/013-phase3-experiment-spec-and-runner-contract.md`
- Informs: `docs/policy/cross-platform-paths.md`

## Implementation
- Path test script: `scripts/test-paths.sh`
- Experiment spec: `docs/experiments/cross-platform-paths.exp`
- Report output: `docs/experiments/cross-platform-paths.md`
- Platform note: Windows behavior is validated via explicit Windows-path cases and conversion logic on a Darwin host (`--platform windows` mode), with guidance for WSL/Cygwin follow-up runs.
