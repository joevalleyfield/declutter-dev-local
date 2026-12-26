from __future__ import annotations

import json
import subprocess

import pytest

from declutter_dev_local.env_exports import parse_project_and_techs, render_activate, render_exports, resolve_techs
from declutter_dev_local.planner import project_slug
from declutter_dev_local.state_gc import scan_dev_local


def test_parse_project_and_techs_defaults_to_python() -> None:
    project, techs = parse_project_and_techs([])
    assert project == "."
    assert techs == ["python"]


def test_parse_project_and_techs_first_tech_implies_default_project() -> None:
    project, techs = parse_project_and_techs(["python", "node"])
    assert project == "."
    assert techs == ["python", "node"]


def test_parse_project_and_techs_project_then_defaults() -> None:
    project, techs = parse_project_and_techs(["/tmp/repo"])
    assert project == "/tmp/repo"
    assert techs == ["python"]


def test_resolve_techs_all_expansion_and_dedupe() -> None:
    assert resolve_techs(["all", "python-all", "tmp"]) == ["python-all", "node", "rust", "tmp"]


def test_resolve_techs_unknown_raises() -> None:
    with pytest.raises(ValueError, match="unknown_technology"):
        resolve_techs(["bogus"])


def test_render_exports_respects_declutter_base_override(tmp_path) -> None:
    override = tmp_path / "devlocal-override"
    output = render_exports([str(tmp_path), "python"], env={"DECLUTTER_BASE_OVERRIDE": str(override)})
    assert f'export DECLUTTER_BASE="{override}"' in output
    assert f'export DECLUTTER_ROOT="{override}/' in output
    assert f'export UV_PROJECT_ENVIRONMENT="{override}/state/python/' in output


@pytest.mark.skipif(__import__("os").name == "nt", reason="POSIX bash activate script test")
def test_render_activate_writes_provenance_marker_resolved_by_gc(tmp_path) -> None:
    override = tmp_path / "devlocal-override"
    project = tmp_path / "my app"
    project.mkdir()
    slug = project_slug(str(project))

    script = render_activate([str(project), "rust"], env={"DECLUTTER_BASE_OVERRIDE": str(override)})
    assert 'provenance.json' in script
    subprocess.run(["bash", "-c", script], check=True)

    prov_path = override / slug / "provenance.json"
    assert prov_path.is_file()
    data = json.loads(prov_path.read_text(encoding="utf-8"))
    assert data["project_root"] == str(project.resolve())
    assert data["slug"] == slug
    assert data["techs"] == ["rust"]

    # Delete project dir and confirm gc classifies it as orphaned via provenance.json
    project.rmdir()
    report = scan_dev_local(base=override, scope="all", scan_roots=[])
    assert report["summary"]["counts"]["orphaned"] == 1
    entry = report["entries"][0]
    assert entry["slug"] == slug
    assert entry["provenance_source"] == "provenance.json"
