from __future__ import annotations

import json
from pathlib import Path
import sys

from declutter_dev_local.declutter_cli import main as declutter_main
from declutter_dev_local.dynamic_audit import main as dynamic_audit_main, run_dynamic_audit


def _py_cmd(code: str) -> str:
    return f'"{sys.executable}" -c "{code}"'


def test_run_dynamic_audit_detects_create_modify_delete(tmp_path: Path) -> None:
    target = tmp_path / "sample.txt"
    target.write_text("before\n", encoding="utf-8")

    command = _py_cmd(
        "from pathlib import Path; "
        "p=Path('sample.txt'); "
        "p.write_text('after\\n'); "
        "Path('new.txt').write_text('new\\n'); "
        "Path('sample.txt').unlink()"
    )

    code, report = run_dynamic_audit(str(tmp_path), command)
    assert code == 0
    assert report["summary"]["total_events"] >= 2
    kinds = {event["type"] for event in report["events"]}
    assert "create" in kinds
    assert "delete" in kinds


def test_audit_dynamic_cli_writes_json_report(tmp_path: Path, capsys) -> None:
    rc = dynamic_audit_main([str(tmp_path), "--command", _py_cmd("open('a.txt','w').write('x')"), "--json"])
    out = capsys.readouterr().out

    assert rc == 0
    payload = json.loads(out)
    assert payload["path"] == str(tmp_path.resolve())
    assert payload["command_exit_code"] == 0
    reports = list((tmp_path / ".declutter").glob("audit-dynamic-*.json"))
    assert reports


def test_declutter_cli_audit_command_path(tmp_path: Path, capsys) -> None:
    rc = declutter_main(["audit", "--command", _py_cmd("open('b.txt','w').write('y')"), str(tmp_path)])
    out = capsys.readouterr().out

    assert rc == 0
    assert "total_events=" in out
    assert "report=" in out
