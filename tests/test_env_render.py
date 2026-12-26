from __future__ import annotations

from pathlib import Path
import json
import os
import subprocess
import sys
import tomllib

import pytest

from declutter_dev_local.env_exports import resolve_plan
from declutter_dev_local.env_render import render_workspace


ROOT = Path(__file__).resolve().parents[1]


def test_render_workspace_writes_pointer_and_central_env(tmp_path, monkeypatch) -> None:
    project = tmp_path / "project"
    project.mkdir()
    override = tmp_path / "devlocal"
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(override))

    result = render_workspace([str(project), "python", "node"])

    pointer = Path(result["local_pointer"])
    rendered_sh = Path(result["rendered_env_sh"])
    rendered_ps1 = Path(result["rendered_env_ps1"])
    rendered_cmd = Path(result["rendered_env_cmd"])
    metadata = Path(result["workspace_dir"]) / "render-metadata.json"

    assert pointer.exists()
    assert rendered_sh.exists()
    assert rendered_ps1.exists()
    assert rendered_cmd.exists()
    assert metadata.exists()

    pointer_text = pointer.read_text()
    assert 'DECLUTTER_RENDER_VERSION="1"' in pointer_text
    assert f'DECLUTTER_RENDERED_ENV_SH="{rendered_sh}"' in pointer_text
    assert f'DECLUTTER_RENDERED_ENV_PS1="{rendered_ps1}"' in pointer_text
    assert f'DECLUTTER_RENDERED_ENV_CMD="{rendered_cmd}"' in pointer_text

    rendered_sh_text = rendered_sh.read_text()
    assert 'export DECLUTTER_PROJECT_ROOT="' in rendered_sh_text
    assert "export PYTHONPYCACHEPREFIX=" in rendered_sh_text
    assert "export npm_config_cache=" in rendered_sh_text
    assert "$Env:DECLUTTER_PROJECT_ROOT =" in rendered_ps1.read_text()
    assert 'set "DECLUTTER_PROJECT_ROOT=' in rendered_cmd.read_text()

    metadata_json = json.loads(metadata.read_text())
    assert metadata_json["project_root"] == str(project.resolve())
    assert metadata_json["techs"] == ["python", "node"]
    assert metadata_json["rendered_env_ps1"] == str(rendered_ps1)
    assert metadata_json["rendered_env_cmd"] == str(rendered_cmd)


def test_cli_env_render_json(tmp_path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    override = tmp_path / "devlocal"

    env = dict(os.environ)
    existing = env.get("PYTHONPATH", "")
    src_path = str(ROOT / "src")
    env["PYTHONPATH"] = f"{src_path}{os.pathsep}{existing}" if existing else src_path
    env["DECLUTTER_BASE_OVERRIDE"] = str(override)

    result = subprocess.run(
        [sys.executable, "-m", "declutter_dev_local.cli", "env", "render", str(project), "python", "--json"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["project_root"] == str(project.resolve())
    assert Path(payload["local_pointer"]).exists()
    assert Path(payload["rendered_env_sh"]).exists()
    assert Path(payload["rendered_env_ps1"]).exists()
    assert Path(payload["rendered_env_cmd"]).exists()


@pytest.mark.parametrize("tech", ["python", "python-all", "all"])
def test_python_render_creates_codex_and_claude_configs(tmp_path, monkeypatch, tech) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    render_workspace([str(tmp_path), tech])
    config = tomllib.loads((tmp_path / ".codex/config.toml").read_text())
    policy = config["shell_environment_policy"]
    assert policy["inherit"] == "all"
    state_python = resolve_plan(str(tmp_path))["state_python"]
    expected_python = {
        "UV_PROJECT_ENVIRONMENT": f"{state_python}/uv-project-env",
        "UV_CACHE_DIR": f"{state_python}/uv-cache",
        "PYTHONPYCACHEPREFIX": f"{state_python}/pycache",
        "PIP_CACHE_DIR": f"{state_python}/pip-cache",
    }
    for k, v in expected_python.items():
        assert policy["set"][k] == v

    claude = json.loads((tmp_path / ".claude/settings.local.json").read_text())
    for k, v in expected_python.items():
        assert claude["env"][k] == v
    if tech == "all":
        assert "CARGO_TARGET_DIR" in policy["set"]
        assert "npm_config_cache" in policy["set"]
        assert "TMPDIR" in policy["set"]
        assert "CARGO_TARGET_DIR" in claude["env"]


@pytest.mark.parametrize("policy", [
    '[shell_environment_policy]\ninherit = "none"\nexclude = ["SECRET_*"]\n[shell_environment_policy.set]\nCUSTOM = "keep"\nUV_CACHE_DIR = "old"\n',
    '[shell_environment_policy]\ninherit = "none"\nexclude = ["SECRET_*"]\nset = { CUSTOM = "keep", UV_CACHE_DIR = "old" }\n',
])
def test_codex_merge_preserves_settings_and_is_idempotent(tmp_path, monkeypatch, policy) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    config_path = tmp_path / ".codex/config.toml"
    config_path.parent.mkdir()
    config_path.write_text('# Keep this comment\nmodel = "example"\n[features]\nexample = true\n' + policy)
    render_workspace([str(tmp_path), "python"])
    first = config_path.read_bytes()
    first_mtime = config_path.stat().st_mtime_ns
    config = tomllib.loads(first.decode())
    assert config["model"] == "example"
    assert config["features"] == {"example": True}
    assert config["shell_environment_policy"]["inherit"] == "none"
    assert config["shell_environment_policy"]["exclude"] == ["SECRET_*"]
    assert config["shell_environment_policy"]["set"]["CUSTOM"] == "keep"
    assert config["shell_environment_policy"]["set"]["UV_CACHE_DIR"] != "old"
    assert b"# Keep this comment" in first
    render_workspace([str(tmp_path), "python"])
    assert config_path.read_bytes() == first
    assert config_path.stat().st_mtime_ns == first_mtime


@pytest.mark.parametrize("variable", ["DECLUTTER_BASE", "DECLUTTER_BASE_OVERRIDE"])
def test_codex_paths_follow_changed_base(tmp_path, monkeypatch, variable) -> None:
    monkeypatch.delenv("DECLUTTER_BASE_OVERRIDE", raising=False)
    monkeypatch.delenv("DECLUTTER_BASE", raising=False)
    special = "space ü 'quote'" if os.name == "nt" else 'space ü "quote" \\backslash'
    for base in [tmp_path / "first", tmp_path / special]:
        monkeypatch.setenv(variable, str(base))
        result = render_workspace([str(tmp_path), "python"])
        config = tomllib.loads((tmp_path / ".codex/config.toml").read_text(encoding="utf-8"))
        environment = config["shell_environment_policy"]["set"]
        for key, suffix in {
            "UV_PROJECT_ENVIRONMENT": "uv-project-env", "UV_CACHE_DIR": "uv-cache",
            "PYTHONPYCACHEPREFIX": "pycache", "PIP_CACHE_DIR": "pip-cache",
        }.items():
            assert environment[key] == f'{base}/state/python/{result["slug"]}/{suffix}'


@pytest.mark.parametrize("tech,expected_key", [
    ("node", "npm_config_cache"),
    ("rust", "CARGO_TARGET_DIR"),
    ("tmp", "TMPDIR"),
])
def test_non_python_render_populates_codex_and_claude(tmp_path, monkeypatch, tech, expected_key) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    render_workspace([str(tmp_path), tech])
    codex = tomllib.loads((tmp_path / ".codex/config.toml").read_text())
    claude = json.loads((tmp_path / ".claude/settings.local.json").read_text())
    assert expected_key in codex["shell_environment_policy"]["set"]
    assert expected_key in claude["env"]


def test_render_target_none_skips_agent_and_ide_emitters(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    render_workspace([str(tmp_path), "python"], targets=["none"])
    assert not (tmp_path / ".codex").exists()
    assert not (tmp_path / ".claude").exists()
    assert not (tmp_path / ".envrc").exists()
    assert not (tmp_path / ".vscode").exists()


def test_render_target_all_emits_direnv_vscode_and_merges_claude(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    (tmp_path / ".envrc").write_text("# user envrc\nexport FOO=bar\n", encoding="utf-8")
    (tmp_path / ".vscode").mkdir()
    (tmp_path / ".vscode/settings.json").write_text('{"editor.tabSize": 4}\n', encoding="utf-8")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude/settings.local.json").write_text('{"permissions": {"allow": []}}\n', encoding="utf-8")

    result = render_workspace([str(tmp_path), "python"], targets=["all"])
    # Idempotent re-render
    render_workspace([str(tmp_path), "python"], targets=["all"])

    envrc = (tmp_path / ".envrc").read_text(encoding="utf-8")
    assert "# user envrc" in envrc
    assert envrc.count("# >>> declutter direnv >>>") == 1
    assert ".declutter/workspace.env" in envrc

    vscode = json.loads((tmp_path / ".vscode/settings.json").read_text(encoding="utf-8"))
    assert vscode["editor.tabSize"] == 4
    assert vscode["python.defaultInterpreterPath"].endswith("uv-project-env/bin/python") or vscode[
        "python.defaultInterpreterPath"
    ].endswith("uv-project-env/Scripts/python.exe")

    claude = json.loads((tmp_path / ".claude/settings.local.json").read_text(encoding="utf-8"))
    assert claude["permissions"] == {"allow": []}
    assert "UV_PROJECT_ENVIRONMENT" in claude["env"]

    # Manual-sourcing header comments exist in env.sh / env.ps1 / env.cmd
    assert "Manual load:" in Path(result["rendered_env_sh"]).read_text(encoding="utf-8")
    assert "Manual load:" in Path(result["rendered_env_ps1"]).read_text(encoding="utf-8")
    assert "Manual load:" in Path(result["rendered_env_cmd"]).read_text(encoding="utf-8")


@pytest.mark.parametrize("original", [
    'model = "example"\n',
    '[shell_environment_policy.set]\nCUSTOM = "keep"\n',
])
def test_codex_merge_adds_missing_sections(tmp_path, monkeypatch, original) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    path = tmp_path / ".codex/config.toml"
    path.parent.mkdir()
    path.write_text(original)
    render_workspace([str(tmp_path), "python"])
    config = tomllib.loads(path.read_text())
    assert config["shell_environment_policy"]["inherit"] == "all"
    assert len(config["shell_environment_policy"]["set"]) >= 4


@pytest.mark.parametrize("original", ['invalid [', 'shell_environment_policy = "wrong"', '[shell_environment_policy]\nset = []'])
def test_codex_invalid_config_is_not_overwritten(tmp_path, monkeypatch, original) -> None:
    monkeypatch.setenv("DECLUTTER_BASE_OVERRIDE", str(tmp_path / "state"))
    path = tmp_path / ".codex/config.toml"
    path.parent.mkdir()
    path.write_text(original)
    with pytest.raises(ValueError):
        render_workspace([str(tmp_path), "python"])
    assert path.read_text() == original
