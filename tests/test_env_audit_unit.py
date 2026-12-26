from __future__ import annotations

from pathlib import Path

import pytest

from declutter_dev_local.env_audit import collect_residual_paths, render_audit


def test_render_audit_clean_project(tmp_path: Path) -> None:
    code, output = render_audit(str(tmp_path))
    assert code == 0
    assert output == "residual=none\n"


def test_render_audit_residual_found(tmp_path: Path) -> None:
    (tmp_path / "src" / "__pycache__").mkdir(parents=True)
    (tmp_path / ".pytest_cache").mkdir()

    code, output = render_audit(str(tmp_path))
    assert code == 1
    assert "residual=" in output
    assert "__pycache__" in output
    assert ".pytest_cache" in output


def test_collect_residual_paths_sorted_unique(tmp_path: Path) -> None:
    (tmp_path / "a" / "__pycache__").mkdir(parents=True)
    (tmp_path / "b" / "__pycache__").mkdir(parents=True)

    _, residual = collect_residual_paths(str(tmp_path))
    assert residual == sorted(residual)
    assert len(residual) == len(set(residual))


def test_collect_residual_paths_invalid_project() -> None:
    with pytest.raises(FileNotFoundError, match="error=invalid_project_path"):
        collect_residual_paths("/path/does/not/exist")


def test_render_audit_declutter_policy_flags_unknown_files(tmp_path: Path) -> None:
    declutter = tmp_path / ".declutter"
    declutter.mkdir()
    (declutter / "workspace.env").write_text('DECLUTTER_RENDER_VERSION="1"\n')
    (declutter / "notes.txt").write_text("not allowed\n")

    code, output = render_audit(str(tmp_path))
    assert code == 1
    assert "notes.txt" in output


def test_render_audit_declutter_policy_flags_oversized_pointer(tmp_path: Path) -> None:
    declutter = tmp_path / ".declutter"
    declutter.mkdir()
    (declutter / "workspace.env").write_text("X" * 5000)

    code, output = render_audit(str(tmp_path))
    assert code == 1
    assert "workspace.env" in output
