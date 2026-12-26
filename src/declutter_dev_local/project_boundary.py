from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess


MARKERS = ("pyproject.toml", "package.json", "Cargo.toml", "go.mod")


@dataclass(frozen=True)
class BoundaryResolution:
    boundary_path: str
    confidence: float
    rationale: str


def _resolve_git_root(start: Path) -> Path | None:
    result = subprocess.run(
        ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    raw = result.stdout.strip()
    if not raw:
        return None
    candidate = Path(raw)
    if candidate.exists() and candidate.is_dir():
        return candidate.resolve()
    return None


def _resolve_marker_root(start: Path, ceiling: Path) -> Path | None:
    current = start.resolve()
    ceiling = ceiling.resolve()
    while True:
        if any((current / marker).exists() for marker in MARKERS):
            return current
        if current == ceiling or current.parent == current:
            return None
        current = current.parent


def resolve_project_boundary(path: str | None = None) -> BoundaryResolution:
    if path:
        explicit = Path(path).expanduser().resolve()
        if not explicit.exists() or not explicit.is_dir():
            raise FileNotFoundError(f"error=invalid_project_path:{path}")
        return BoundaryResolution(
            boundary_path=str(explicit),
            confidence=1.0,
            rationale="explicit path argument",
        )

    cwd = Path.cwd().resolve()
    home = Path.home().resolve()

    git_root = _resolve_git_root(cwd)
    if git_root is not None:
        return BoundaryResolution(
            boundary_path=str(git_root),
            confidence=0.95,
            rationale="detected git root from current directory",
        )

    marker_root = _resolve_marker_root(cwd, home)
    if marker_root is not None:
        return BoundaryResolution(
            boundary_path=str(marker_root),
            confidence=0.85,
            rationale="detected workspace marker while ascending directories",
        )

    return BoundaryResolution(
        boundary_path=str(cwd),
        confidence=0.5,
        rationale="fallback to current directory",
    )
