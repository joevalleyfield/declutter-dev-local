from __future__ import annotations

from pathlib import Path
import subprocess

import pytest

from declutter_dev_local.project_boundary import resolve_project_boundary


@pytest.fixture
def temp_git_repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["git", "config", "user.name", "Dev"], cwd=root, check=True, capture_output=True, text=True)
    return root


def test_resolve_project_boundary_explicit_path(temp_git_repo: Path) -> None:
    result = resolve_project_boundary(str(temp_git_repo))
    assert result.boundary_path == str(temp_git_repo.resolve())
    assert result.confidence == 1.0
    assert "explicit" in result.rationale


def test_resolve_project_boundary_nested_repo_prefers_nearest(tmp_path: Path) -> None:
    outer = tmp_path / "outer"
    outer.mkdir()
    subprocess.run(["git", "init"], cwd=outer, check=True, capture_output=True, text=True)

    inner = outer / "inner"
    inner.mkdir()
    subprocess.run(["git", "init"], cwd=inner, check=True, capture_output=True, text=True)

    start = inner / "pkg"
    start.mkdir()
    prev = Path.cwd()
    try:
        import os

        os.chdir(start)
        result = resolve_project_boundary()
    finally:
        os.chdir(prev)

    assert result.boundary_path == str(inner.resolve())
    assert result.confidence == 0.95


def test_resolve_project_boundary_invalid_path() -> None:
    with pytest.raises(FileNotFoundError, match="error=invalid_project_path"):
        resolve_project_boundary("/path/does/not/exist")
