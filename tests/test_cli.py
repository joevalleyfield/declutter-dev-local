from declutter_dev_local.cli import main


def test_cli_plan_json(capsys) -> None:
    rc = main(["plan", ".", "--json"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "\"project_root\"" in out
    assert "\"slug\"" in out


def test_cli_env_exports_python(capsys) -> None:
    rc = main(["env", "exports", ".", "python"])
    out = capsys.readouterr().out
    assert rc == 0
    assert 'export DECLUTTER_PROJECT_ROOT="' in out
    assert 'export UV_PROJECT_ENVIRONMENT="' in out


def test_cli_env_activate_python(capsys) -> None:
    rc = main(["env", "activate", ".", "python"])
    out = capsys.readouterr().out
    assert rc == 0
    assert 'export UV_PROJECT_ENVIRONMENT="' in out
    assert 'mkdir -p "$PYTHONPYCACHEPREFIX"' in out


def test_cli_env_audit_clean(capsys, tmp_path) -> None:
    rc = main(["env", "audit", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 0
    assert out == "residual=none\n"
