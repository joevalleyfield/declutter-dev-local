from __future__ import annotations

import json
from pathlib import Path
import subprocess

import pytest

from declutter_dev_local.static_audit import build_static_audit_report


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


@pytest.fixture
def git_project(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init")
    _git(root, "config", "user.email", "dev@example.com")
    _git(root, "config", "user.name", "Dev")

    (root / "tracked.py").write_text("print('tracked')\n", encoding="utf-8")
    _git(root, "add", "tracked.py")
    _git(root, "commit", "-m", "init")

    (root / "scratch.log").write_text("temp\n", encoding="utf-8")
    (root / "nested").mkdir()
    (root / "nested" / "note.txt").write_text("note\n", encoding="utf-8")
    return root


def test_build_static_audit_report_counts_and_files(git_project: Path) -> None:
    report = build_static_audit_report(str(git_project))

    assert report.tracked_count == 1
    assert report.untracked_count == 2
    assert report.total_file_count >= 3
    assert [f.path for f in report.files] == ["nested/note.txt", "scratch.log"]
    assert report.extension_breakdown[".log"] == 1
    assert report.extension_breakdown[".txt"] == 1


def test_audit_static_cli_writes_timestamped_json(git_project: Path, capsys) -> None:
    from declutter_dev_local.static_audit import main as static_audit_main

    rc = static_audit_main([str(git_project)])
    out = capsys.readouterr().out

    assert rc == 0
    report_line = next(line for line in out.splitlines() if line.startswith("report="))
    report_path = Path(report_line.split("=", 1)[1])
    assert report_path.exists()
    assert report_path.parent == git_project / ".declutter"
    assert report_path.name.startswith("audit-static-")
    assert report_path.suffix == ".json"

    payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert payload["path"] == str(git_project.resolve())
    assert payload["untracked_count"] == 2


def test_build_static_audit_report_invalid_path() -> None:
    with pytest.raises(FileNotFoundError, match="error=invalid_project_path"):
        build_static_audit_report("/path/does/not/exist")
