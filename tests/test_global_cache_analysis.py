from __future__ import annotations

import json
from pathlib import Path
import subprocess

from declutter_dev_local.global_cache_analysis import build_analysis, write_gc_script, write_markdown_report


def test_build_analysis_detects_cache_metrics(tmp_path: Path) -> None:
    home = tmp_path / "home"
    npm_cache = home / ".npm" / "_cacache"
    npm_cache.mkdir(parents=True)
    (npm_cache / "pkg.tgz").write_bytes(b"x" * 1024)

    payload = build_analysis(home)
    rows = {row["label"]: row for row in payload["caches"]}

    assert "npm_cacache" in rows
    assert rows["npm_cacache"]["exists"] is True
    assert rows["npm_cacache"]["cache_size_bytes"] >= 1024
    assert rows["npm_cacache"]["file_count"] >= 1


def test_report_and_gc_script_written(tmp_path: Path) -> None:
    home = tmp_path / "home"
    pip_cache = home / ".cache" / "pip"
    pip_cache.mkdir(parents=True)
    (pip_cache / "wheel.whl").write_bytes(b"z" * 2048)

    payload = build_analysis(home)
    out_dir = home / ".declutter"
    report = write_markdown_report(payload, out_dir)
    gc_script = write_gc_script(payload, out_dir)

    assert report.exists()
    assert "# Global Cache Analysis" in report.read_text(encoding="utf-8")
    assert gc_script.exists()
    text = gc_script.read_text(encoding="utf-8")
    assert "find \"" in text
    assert "-mtime +" in text


def test_analyze_global_caches_cli_json_and_gc(tmp_path: Path, capsys) -> None:
    from declutter_dev_local.global_cache_analysis import main as cache_main

    home = tmp_path / "home"
    (home / ".cache" / "yarn").mkdir(parents=True)
    (home / ".cache" / "yarn" / "cache.tgz").write_bytes(b"abc")

    rc = cache_main(["--home", str(home), "--json", "--gc-script"])
    out = capsys.readouterr().out

    assert rc == 0
    lines = [line for line in out.splitlines() if line.strip()]
    gc_line = next(line for line in lines if line.startswith("gc_script="))
    assert Path(gc_line.split("=", 1)[1]).exists()

    json_text = "\n".join(line for line in lines if not line.startswith("gc_script="))
    payload = json.loads(json_text)
    assert payload["home"] == str(home.resolve())
