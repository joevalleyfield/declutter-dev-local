from __future__ import annotations

import os
from pathlib import Path
from typing import Final


AUDIT_PATTERNS: Final[tuple[str, ...]] = (
    "*/__pycache__",
    "*/.pytest_cache",
    "*/.mypy_cache",
    "*/.ruff_cache",
    "*/.venv",
    "*/venv",
    "*/node_modules",
    "*/dist",
    "*/build",
    "*/target",
    "*/.cache",
    "*/.npm-cache",
    "*/.uv-cache",
)

DECLUTTER_DIRNAME: Final[str] = ".declutter"
DECLUTTER_ALLOWED_FILES: Final[set[str]] = {"workspace.env"}
DECLUTTER_POINTER_MAX_BYTES: Final[int] = 4096


def _collect_declutter_policy_violations(root_path: Path) -> list[str]:
    declutter_dir = root_path / DECLUTTER_DIRNAME
    if not declutter_dir.exists() or not declutter_dir.is_dir():
        return []

    violations: list[str] = []
    for child in sorted(declutter_dir.iterdir(), key=lambda p: p.name):
        if child.name not in DECLUTTER_ALLOWED_FILES:
            violations.append(str(child.resolve()))
            continue
        if child.is_file() and child.stat().st_size > DECLUTTER_POINTER_MAX_BYTES:
            violations.append(str(child.resolve()))
    return violations


def collect_residual_paths(project: str) -> tuple[str, list[str]]:
    project_path = Path(project)
    if not project_path.exists() or not project_path.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project}")

    root = str(project_path.resolve())
    root_path = Path(root)

    residual: list[str] = []
    seen: set[str] = set()
    for pattern in AUDIT_PATTERNS:
        target_name = pattern.rsplit("/", 1)[-1]
        matches: list[str] = []
        for dirpath, dirnames, _filenames in os.walk(root):
            for dirname in dirnames:
                if dirname != target_name:
                    continue
                full = str((Path(dirpath) / dirname).resolve())
                if full in seen:
                    continue
                seen.add(full)
                matches.append(full)
        residual.extend(sorted(matches))

    residual.extend(_collect_declutter_policy_violations(root_path))

    return root, residual


def render_audit(project: str) -> tuple[int, str]:
    _root, residual = collect_residual_paths(project)
    if not residual:
        return 0, "residual=none\n"

    lines = [f"residual={path}" for path in residual]
    return 1, "\n".join(lines) + "\n"
