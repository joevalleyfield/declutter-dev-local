from __future__ import annotations

import json
from pathlib import Path

import pytest

from declutter_dev_local.planner import project_slug
from declutter_dev_local.state_gc import (
    _assert_safe_delete_path,
    parse_slug,
    prune_entries,
    render_gc_script,
    render_human,
    scan_dev_local,
)


def _write_direct_url(state_python_dir: Path, dist_name: str, target_path: Path) -> None:
    dist_info = state_python_dir / "uv-project-env" / "lib" / "python3.12" / "site-packages" / f"{dist_name}-0.1.0.dist-info"
    dist_info.mkdir(parents=True, exist_ok=True)
    (dist_info / "direct_url.json").write_text(
        json.dumps({"url": f"file://{target_path}", "dir_info": {"editable": True}}),
        encoding="utf-8",
    )


def _write_pth(state_python_dir: Path, filename: str, content: str) -> None:
    sp = state_python_dir / "uv-project-env" / "lib" / "python3.12" / "site-packages"
    sp.mkdir(parents=True, exist_ok=True)
    (sp / filename).write_text(content, encoding="utf-8")


def test_parse_slug_valid_and_invalid() -> None:
    assert parse_slug("toas-py315_e632aeb0") == ("toas-py315", "e632aeb0")
    assert parse_slug("my_proj_0123abcd") == ("my_proj", "0123abcd")
    assert parse_slug("not-a-slug") is None
    assert parse_slug("badhash_zzzzzzzz") is None


def test_scan_classifies_live_orphaned_and_review_with_hash_verification(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"
    projects = tmp_path / "Projects"
    projects.mkdir()

    # 1. Live project (exists + has pyproject.toml)
    live_repo = projects / "alpha"
    live_repo.mkdir()
    (live_repo / "pyproject.toml").write_text("[project]\nname='alpha'\n", encoding="utf-8")
    live_slug = project_slug(str(live_repo))
    live_state = base / "state" / "python" / live_slug
    _write_direct_url(live_state, "alpha", live_repo)

    # 2. Orphaned project (deleted repo, resolved via direct_url.json + sibling symlink & stub)
    orphan_repo = projects / "gone-repo"
    orphan_slug = project_slug(str(orphan_repo))
    orphan_state = base / "state" / "python" / orphan_slug
    _write_direct_url(orphan_state, "gone_repo", orphan_repo)
    (orphan_state / "uv-cache").mkdir(parents=True, exist_ok=True)
    (orphan_state / "uv-cache" / "wheel.whl").write_bytes(b"x" * 2048)
    (base / orphan_slug).mkdir(parents=True, exist_ok=True)
    venvs_dir = base / "state" / "python-venvs"
    venvs_dir.mkdir(parents=True, exist_ok=True)
    (venvs_dir / orphan_slug).symlink_to(f"../python/{orphan_slug}/uv-project-env")

    # 3. Non-project parent dir whose venv contains an editable install of a child repo
    #    (reproduces Projects_c026b5b4 pointing at Projects/alpha)
    parent_slug = project_slug(str(projects))
    parent_state = base / "state" / "python" / parent_slug
    _write_direct_url(parent_state, "alpha", live_repo)

    # 4. Unmapped empty stub (like repo_* test artifacts)
    empty_slug = "repo_deadbeef"
    (base / "state" / "python" / empty_slug / "pip-cache").mkdir(parents=True, exist_ok=True)

    # 5. Unmapped with data (direct_url points to unrelated path whose hash does not match)
    unmapped_slug = "mystery_12345678"
    unmapped_state = base / "state" / "python" / unmapped_slug
    _write_direct_url(unmapped_state, "other", projects / "something-else")

    report = scan_dev_local(base=base, scope="python", scan_roots=[projects])
    by_slug = {e["slug"]: e for e in report["entries"]}

    assert by_slug[live_slug]["status"] == "live"
    assert by_slug[live_slug]["reason"] == "project_root_exists"
    assert by_slug[live_slug]["project_root"] == str(live_repo.resolve())

    assert by_slug[orphan_slug]["status"] == "orphaned"
    assert by_slug[orphan_slug]["reason"] == "project_root_missing"
    assert by_slug[orphan_slug]["project_root"] == str(orphan_repo)
    assert set(by_slug[orphan_slug]["categories"]) == {"declutter_root", "python_venv_symlink", "state_python"}
    assert by_slug[orphan_slug]["size_bytes"] >= 2048

    # Parent dir must resolve to Projects (not alpha) and be flagged review/non_project_root
    assert by_slug[parent_slug]["status"] == "review"
    assert by_slug[parent_slug]["reason"] == "non_project_root"
    assert by_slug[parent_slug]["project_root"] == str(projects.resolve())

    assert by_slug[empty_slug]["status"] == "review"
    assert by_slug[empty_slug]["reason"] == "unmapped_empty_stub"

    assert by_slug[unmapped_slug]["status"] == "review"
    assert by_slug[unmapped_slug]["reason"] == "unmapped_with_data"
    assert by_slug[unmapped_slug]["project_root"] is None


def test_provenance_resolution_via_pth_render_metadata_and_provenance_json(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"

    # Resolved via .pth pointing to <root>/src
    pth_root = tmp_path / "pth-app"
    pth_slug = project_slug(str(pth_root))
    _write_pth(base / "state" / "python" / pth_slug, "_pth_app.pth", f"{pth_root / 'src'}\n")

    # Resolved via workspaces/<slug>/render-metadata.json
    render_root = tmp_path / "rendered-app"
    render_slug = project_slug(str(render_root))
    (base / "state" / "python" / render_slug).mkdir(parents=True, exist_ok=True)
    ws_dir = base / "workspaces" / render_slug
    ws_dir.mkdir(parents=True, exist_ok=True)
    (ws_dir / "render-metadata.json").write_text(
        json.dumps({"project_root": str(render_root), "slug": render_slug}),
        encoding="utf-8",
    )

    # Resolved via <base>/<slug>/provenance.json
    prov_root = tmp_path / "prov-app"
    prov_slug = project_slug(str(prov_root))
    (base / "state" / "python" / prov_slug).mkdir(parents=True, exist_ok=True)
    (base / prov_slug).mkdir(parents=True, exist_ok=True)
    (base / prov_slug / "provenance.json").write_text(
        json.dumps({"project_root": str(prov_root)}),
        encoding="utf-8",
    )

    report = scan_dev_local(base=base, scope="python", scan_roots=[])
    by_slug = {e["slug"]: e for e in report["entries"]}

    assert by_slug[pth_slug]["status"] == "orphaned"
    assert by_slug[pth_slug]["provenance_source"] == "pth"

    assert by_slug[render_slug]["status"] == "orphaned"
    assert by_slug[render_slug]["provenance_source"] == "render-metadata.json"

    assert by_slug[prov_slug]["status"] == "orphaned"
    assert by_slug[prov_slug]["provenance_source"] == "provenance.json"


def test_scope_all_includes_rust_build_dirs(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"
    rust_root = tmp_path / "omega-scratch"
    rust_slug = project_slug(str(rust_root))
    (base / "build" / "rust" / rust_slug / "target").mkdir(parents=True, exist_ok=True)
    (base / "build" / "rust" / rust_slug / "target" / "artifact.rlib").write_bytes(b"a" * 1024)
    (base / rust_slug).mkdir(parents=True, exist_ok=True)
    (base / rust_slug / "provenance.json").write_text(
        json.dumps({"project_root": str(rust_root)}),
        encoding="utf-8",
    )

    py_report = scan_dev_local(base=base, scope="python", scan_roots=[])
    assert py_report["summary"]["total_entries"] == 0

    all_report = scan_dev_local(base=base, scope="all", scan_roots=[])
    assert all_report["summary"]["total_entries"] == 1
    entry = all_report["entries"][0]
    assert entry["slug"] == rust_slug
    assert entry["status"] == "orphaned"
    assert "build_rust" in entry["categories"]
    assert entry["size_bytes"] >= 1024


def test_prune_and_gc_script_respect_safety_boundaries(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"
    live_repo = tmp_path / "live-proj"
    live_repo.mkdir()
    (live_repo / ".git").mkdir()
    live_slug = project_slug(str(live_repo))
    _write_direct_url(base / "state" / "python" / live_slug, "live_proj", live_repo)

    orphan_repo = tmp_path / "old-proj"
    orphan_slug = project_slug(str(orphan_repo))
    orphan_state = base / "state" / "python" / orphan_slug
    _write_direct_url(orphan_state, "old_proj", orphan_repo)
    venvs_dir = base / "state" / "python-venvs"
    venvs_dir.mkdir(parents=True, exist_ok=True)
    orphan_link = venvs_dir / orphan_slug
    orphan_link.symlink_to(f"../python/{orphan_slug}/uv-project-env")

    empty_slug = "repo_abcdef01"
    empty_dir = base / "state" / "python" / empty_slug
    (empty_dir / "pip-cache").mkdir(parents=True, exist_ok=True)

    report = scan_dev_local(base=base, scope="python", scan_roots=[tmp_path])

    # Refuses to prune a live slug even if explicitly requested
    with pytest.raises(ValueError, match="error=refuse_prune_live_slug"):
        prune_entries(report, include_slugs=[live_slug])

    # GC script contains rm -f for symlink and rm -rf for directory, never live_slug
    script = render_gc_script(report)
    assert "rm -f -- " in script
    assert "rm -rf -- " in script
    assert orphan_slug in script
    assert live_slug not in script
    assert empty_slug not in script

    # Default prune removes only orphaned entries and leaves live + review intact
    result = prune_entries(report)
    assert result["removed_slugs"] == [orphan_slug]
    assert not orphan_state.exists()
    assert not orphan_link.exists() and not orphan_link.is_symlink()
    assert (base / "state" / "python" / live_slug).exists()
    assert empty_dir.exists()

    # Opt-in prune_empty_unmapped removes empty stub
    report2 = scan_dev_local(base=base, scope="python", scan_roots=[tmp_path])
    result2 = prune_entries(report2, prune_empty_unmapped=True)
    assert result2["removed_slugs"] == [empty_slug]
    assert not empty_dir.exists()

    # Human summary renders cleanly
    human = render_human(report, prune_result=result)
    assert "Declutter GC Scan" in human
    assert "Pruned 1 slug(s)" in human


def test_assert_safe_delete_path_rejects_outside_and_protected(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"
    base.mkdir()
    outside = tmp_path / "important"
    outside.mkdir()

    with pytest.raises(ValueError, match="error=path_outside_dev_local_base"):
        _assert_safe_delete_path(outside, base)

    with pytest.raises(ValueError, match="error=refuse_delete_protected_path"):
        _assert_safe_delete_path(base / "state", base)

    with pytest.raises(ValueError, match="error=refuse_delete_category_dir"):
        _assert_safe_delete_path(base / "state" / "python", base)


def test_versioned_container_root_without_manifest_is_flagged_review(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    docs = fake_home / "Documents"
    docs.mkdir(parents=True)
    # Documents has .git/.jj (versioned docs) but no code manifest
    (docs / ".git").mkdir()
    (docs / ".jj").mkdir()

    base = tmp_path / "dev.local"
    docs_slug = project_slug(str(docs))
    (base / "state" / "python" / docs_slug / "uv-project-env").mkdir(parents=True)

    report = scan_dev_local(base=base, scope="python", home=fake_home)
    assert len(report["entries"]) == 1
    entry = report["entries"][0]
    assert entry["slug"] == docs_slug
    assert entry["project_root"] == str(docs.resolve())
    assert entry["status"] == "review"
    assert entry["reason"] == "non_project_root"


def test_rust_depinfo_provenance_and_last_modified(tmp_path: Path) -> None:
    base = tmp_path / "dev.local"
    rust_root = tmp_path / "scratch-land"
    rust_slug = project_slug(str(rust_root))
    debug_dir = base / "build" / "rust" / rust_slug / "target" / "debug"
    debug_dir.mkdir(parents=True)
    dep_file = debug_dir / "libdemo.d"
    dep_file.write_text(
        f"{debug_dir / 'libdemo.rlib'}: {debug_dir / 'build' / 'out.rs'} {rust_root / 'crates' / 'demo' / 'src' / 'lib.rs'}\n",
        encoding="utf-8",
    )

    report = scan_dev_local(base=base, scope="all", scan_roots=[])
    assert report["summary"]["total_entries"] == 1
    entry = report["entries"][0]
    assert entry["slug"] == rust_slug
    assert entry["status"] == "orphaned"
    assert entry["provenance_source"] == "cargo_depinfo"
    assert entry["project_root"] == str(rust_root)
    assert entry["last_modified"] is not None
    assert entry["last_modified"].endswith("Z")

    human = render_human(report)
    assert "logical)" in human
    assert entry["last_modified"][:10] in human
