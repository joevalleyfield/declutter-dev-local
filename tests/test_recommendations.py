from __future__ import annotations

from pathlib import Path
import subprocess

import pytest

from declutter_dev_local.recommendations import build_recommendation_preview


@pytest.fixture
def repo_with_python(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["git", "config", "user.name", "Dev"], cwd=root, check=True, capture_output=True, text=True)

    (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (root / "tracked.py").write_text("print('ok')\n", encoding="utf-8")
    subprocess.run(["git", "add", "pyproject.toml", "tracked.py"], cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=root, check=True, capture_output=True, text=True)

    (root / "dist").mkdir()
    (root / "dist" / "bundle.js").write_text("x\n", encoding="utf-8")
    return root


def test_build_recommendation_preview_minimal(repo_with_python: Path) -> None:
    payload = build_recommendation_preview(str(repo_with_python), "minimal")
    assert payload["mode"] == "minimal"
    assert "python" in payload["technologies"]
    assert payload["recommendations"]


def test_build_recommendation_preview_unknown_mode(repo_with_python: Path) -> None:
    with pytest.raises(ValueError, match="error=unknown_mode"):
        build_recommendation_preview(str(repo_with_python), "invalid")
