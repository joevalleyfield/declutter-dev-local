from __future__ import annotations

import json
from pathlib import Path
import subprocess

from declutter_dev_local.classification import build_classification_report


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def test_build_classification_report_uses_gitignore_and_rules(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init")
    _git(root, "config", "user.email", "dev@example.com")
    _git(root, "config", "user.name", "Dev")

    (root / ".gitignore").write_text("ignored.tmp\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (root / "tracked.txt").write_text("tracked\n", encoding="utf-8")
    _git(root, "add", ".gitignore", "pyproject.toml", "tracked.txt")
    _git(root, "commit", "-m", "init")

    (root / "ignored.tmp").write_text("ignored\n", encoding="utf-8")
    (root / "dist").mkdir()
    (root / "dist" / "bundle.js").write_text("x\n", encoding="utf-8")
    (root / "scratch.txt").write_text("scratch\n", encoding="utf-8")

    payload = build_classification_report(str(root))

    rows = {r["path"]: r for r in payload["files"]}
    assert rows["ignored.tmp"]["category"] == "ephemeral"
    assert rows["dist/bundle.js"]["category"] == "ephemeral"
    assert rows["scratch.txt"]["category"] == "ephemeral"
    assert "ephemeral" in payload["summary"]


def test_classify_cli_json_output(tmp_path: Path, capsys) -> None:
    from declutter_dev_local.classification import main as classify_main

    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init")
    _git(root, "config", "user.email", "dev@example.com")
    _git(root, "config", "user.name", "Dev")
    (root / "tracked.txt").write_text("tracked\n", encoding="utf-8")
    _git(root, "add", "tracked.txt")
    _git(root, "commit", "-m", "init")
    (root / "untracked.log").write_text("x\n", encoding="utf-8")

    rc = classify_main(["--json", str(root)])
    out = capsys.readouterr().out

    assert rc == 0
    payload = json.loads(out)
    assert payload["path"] == str(root.resolve())
    assert isinstance(payload["files"], list)
    assert (root / ".declutter").exists()
