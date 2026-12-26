from __future__ import annotations

import json
from pathlib import Path
import subprocess

from declutter_dev_local.recommendations import main as recommendations_main


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def test_recommend_apply_executes_mapped_actions(tmp_path: Path, monkeypatch, capsys) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init")
    _git(root, "config", "user.email", "dev@example.com")
    _git(root, "config", "user.name", "Dev")

    (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (root / "tracked.py").write_text("print('ok')\n", encoding="utf-8")
    _git(root, "add", "pyproject.toml", "tracked.py")
    _git(root, "commit", "-m", "init")
    (root / "dist").mkdir()
    (root / "dist" / "bundle.js").write_text("x\n", encoding="utf-8")

    dev_local_override = tmp_path / "dev.local"
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(dev_local_override))

    rc = recommendations_main([str(root), "--strict", "minimal", "--apply", "--json"])
    out = capsys.readouterr().out

    assert rc == 0
    payload = json.loads(out)
    assert payload["mode"] == "minimal"
    assert payload["actions"]
    assert all(row["status"] == "ok" for row in payload["actions"])
