from declutter_dev_local.env_cli import main


def test_env_cli_exports_python(capsys) -> None:
    rc = main(["exports", ".", "python"])
    out = capsys.readouterr().out
    assert rc == 0
    assert 'export DECLUTTER_PROJECT_ROOT="' in out
    assert 'export UV_PROJECT_ENVIRONMENT="' in out


def test_env_cli_activate_python(capsys) -> None:
    rc = main(["activate", ".", "python"])
    out = capsys.readouterr().out
    assert rc == 0
    assert 'export UV_PROJECT_ENVIRONMENT="' in out
    assert 'mkdir -p "$PYTHONPYCACHEPREFIX"' in out


def test_env_cli_apply_alias_matches_activate(capsys) -> None:
    rc_activate = main(["activate", ".", "python"])
    out_activate = capsys.readouterr().out

    rc_apply = main(["apply", ".", "python"])
    out_apply = capsys.readouterr().out

    assert rc_activate == 0
    assert rc_apply == 0
    assert out_apply == out_activate
