from __future__ import annotations

import json
from pathlib import Path

from declutter_dev_local.declutter_cli import main


def test_declutter_cli_apply_minimal_prints_activate_block(capsys) -> None:
    rc = main(["apply", "--mode", "minimal", "."])
    out = capsys.readouterr().out
    assert rc == 0
    assert 'export UV_PROJECT_ENVIRONMENT="' in out
    assert 'mkdir -p "$PYTHONPYCACHEPREFIX"' in out


def test_declutter_cli_audit_json_schema(capsys) -> None:
    rc = main(["audit", "--json", "."])
    out = capsys.readouterr().out
    assert rc in (0, 1)
    payload = json.loads(out)
    assert payload["project"].endswith("declutter-dev-local")
    assert payload["status"] in {"clean", "residuals_found"}
    assert isinstance(payload["residuals"], list)


def test_declutter_cli_mode_json_preview(capsys) -> None:
    rc = main(["mode", "minimal", ".", "--json"])
    out = capsys.readouterr().out
    assert rc == 0
    payload = json.loads(out)
    assert payload["mode"] == "minimal"
    assert "recommendation_preview" in payload


def test_declutter_cli_gc_dry_run_script_and_prune(tmp_path, capsys) -> None:
    from declutter_dev_local.planner import project_slug

    base = tmp_path / "dev.local"
    orphan_root = tmp_path / "deleted-proj"
    orphan_slug = project_slug(str(orphan_root))
    dist_info = (
        base
        / "state"
        / "python"
        / orphan_slug
        / "uv-project-env"
        / "lib"
        / "python3.12"
        / "site-packages"
        / "demo-0.1.0.dist-info"
    )
    dist_info.mkdir(parents=True)
    (dist_info / "direct_url.json").write_text(
        json.dumps({"url": f"file://{orphan_root}", "dir_info": {"editable": True}}),
        encoding="utf-8",
    )

    # JSON dry-run
    rc = main(["gc", "--base", str(base), "--json"])
    out = capsys.readouterr().out
    assert rc == 0
    payload = json.loads(out)
    assert payload["summary"]["counts"]["orphaned"] == 1
    assert (base / "state" / "python" / orphan_slug).exists()

    # Script to file
    script_path = tmp_path / "cleanup.sh"
    rc = main(["gc", "--base", str(base), "--gc-script", str(script_path)])
    out = capsys.readouterr().out
    assert rc == 0
    assert f"gc_script={script_path.resolve()}" in out
    assert orphan_slug in script_path.read_text(encoding="utf-8")

    # Prune
    rc = main(["gc", "--base", str(base), "--prune", "--json"])
    out = capsys.readouterr().out
    assert rc == 0
    pruned = json.loads(out)
    assert pruned["prune"]["removed_slugs"] == [orphan_slug]
    assert not (base / "state" / "python" / orphan_slug).exists()


def test_declutter_cli_exec_sets_env_writes_provenance_and_propagates_rc(tmp_path, monkeypatch) -> None:
    import sys

    project = tmp_path / "proj"
    project.mkdir()
    override = tmp_path / "dev.local"
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(override))

    out_file = tmp_path / "env_out.json"
    rc = main(
        [
            "exec",
            str(project),
            "python",
            "rust",
            "--",
            sys.executable,
            "-c",
            (
                "import json, os, pathlib; "
                f"pathlib.Path({str(out_file)!r}).write_text(json.dumps({{"
                "'uv': os.environ.get('UV_PROJECT_ENVIRONMENT'), "
                "'cargo': os.environ.get('CARGO_TARGET_DIR'), "
                "'root': os.environ.get('DECLUTTER_ROOT')"
                "}))"
            ),
        ]
    )
    assert rc == 0
    captured = json.loads(out_file.read_text(encoding="utf-8"))
    assert captured["uv"].startswith(str(override))
    assert captured["cargo"].startswith(str(override))
    assert (Path(captured["root"]) / "provenance.json").is_file()

    # Propagates non-zero exit code from child command
    rc_fail = main(["exec", str(project), "--", sys.executable, "-c", "raise SystemExit(7)"])
    assert rc_fail == 7

    # Errors cleanly when -- separator is missing
    rc_missing = main(["exec", str(project)])
    assert rc_missing == 2
