from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shlex
import shutil
from typing import Any
from urllib.parse import unquote, urlparse

from .planner import detect_dev_local_base, normalize_windows_path, path_hash8, project_slug
from .project_boundary import MARKERS as BOUNDARY_MARKERS


SLUG_RE = re.compile(r"^(?P<name>.+)_(?P<hash8>[0-9a-f]{8})$")
RESERVED_TOP_DIRS = frozenset({"state", "build", "store", "history", "workspaces"})
MANIFEST_MARKERS = frozenset((*BOUNDARY_MARKERS, "setup.py", "setup.cfg"))
PROJECT_ROOT_MARKERS = frozenset((*MANIFEST_MARKERS, ".git", ".jj"))
SUPPORTED_SCOPES = frozenset({"python", "all"})


@dataclass(frozen=True)
class ProvenanceMatch:
    project_root: str
    source: str
    evidence: str


@dataclass(frozen=True)
class SlugRecord:
    slug: str
    name: str
    hash8: str
    status: str  # "live" | "orphaned" | "review"
    reason: str
    project_root: str | None
    provenance_source: str | None
    evidence: list[str]
    paths: list[str]
    categories: list[str]
    size_bytes: int
    file_count: int
    has_venv: bool
    last_modified: str | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_slug(dirname: str) -> tuple[str, str] | None:
    match = SLUG_RE.match(dirname)
    if not match:
        return None
    return match.group("name"), match.group("hash8")


def resolve_dev_local_base(base: str | Path | None = None, env: dict[str, str] | None = None) -> Path:
    if base is not None and str(base):
        return Path(base).expanduser().resolve()
    e = env if env is not None else dict(os.environ)
    override = e.get("DECLUTTER_BASE_OVERRIDE") or e.get("DECLUTTER_BASE")
    if override:
        return Path(override).expanduser().resolve()
    return Path(detect_dev_local_base(env=e)).expanduser().resolve()


def _format_bytes(num_bytes: int) -> str:
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{num_bytes} B"


def _measure_path(path: Path) -> tuple[int, int, float]:
    """Return (size_bytes, file_count, max_mtime) without following symlinks."""
    if path.is_symlink():
        return 0, 0, 0.0
    if not path.exists():
        return 0, 0, 0.0
    if path.is_file():
        try:
            st = path.stat(follow_symlinks=False)
            return st.st_size, 1, st.st_mtime
        except OSError:
            return 0, 0, 0.0

    total_size = 0
    file_count = 0
    max_mtime = 0.0
    stack: list[Path] = [path]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            st = entry.stat(follow_symlinks=False)
                            file_count += 1
                            total_size += st.st_size
                            if st.st_mtime > max_mtime:
                                max_mtime = st.st_mtime
                    except OSError:
                        continue
        except OSError:
            continue
    return total_size, file_count, max_mtime


def _candidate_matches_slug(raw_path: str, expected_slug: str) -> str | None:
    """Return the hash-verified ancestor path matching expected_slug, or None."""
    cleaned = raw_path.strip()
    if not cleaned:
        return None
    if cleaned.startswith("file://"):
        parsed = urlparse(cleaned)
        if parsed.netloc and parsed.netloc.endswith(":"):
            cleaned = unquote(f"{parsed.netloc}{parsed.path}")
        else:
            cleaned = unquote(parsed.path)
            if len(cleaned) >= 3 and cleaned[0] == "/" and cleaned[2] == ":" and cleaned[1].isalpha():
                cleaned = cleaned[1:]
            cleaned = normalize_windows_path(cleaned)

    variants: list[Path] = []
    norm = os.path.normpath(cleaned)
    variants.append(Path(norm))
    try:
        resolved = Path(cleaned).resolve()
        if str(resolved) != norm:
            variants.append(resolved)
    except OSError:
        pass

    seen: set[str] = set()
    for start in variants:
        current = start
        while True:
            key = str(current)
            if key not in seen:
                seen.add(key)
                if current.name and f"{current.name}_{path_hash8(key)}" == expected_slug:
                    return key
            if current.parent == current:
                break
            current = current.parent
    return None


def _read_json_project_root(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if isinstance(data, dict):
        root = data.get("project_root")
        if isinstance(root, str) and root.strip():
            return root.strip()
    return None


def _iter_site_packages(venv_dir: Path) -> list[Path]:
    result: list[Path] = []
    if not venv_dir.is_dir():
        return result
    # POSIX: lib/python*/site-packages and lib64/python*/site-packages
    for lib_name in ("lib", "lib64"):
        lib_dir = venv_dir / lib_name
        if lib_dir.is_dir():
            for child in sorted(lib_dir.iterdir()):
                if child.is_dir() and child.name.startswith("python"):
                    sp = child / "site-packages"
                    if sp.is_dir():
                        result.append(sp)
    # Windows: Lib/site-packages
    win_sp = venv_dir / "Lib" / "site-packages"
    if win_sp.is_dir():
        result.append(win_sp)
    return result


def _probe_venv_metadata(venv_dir: Path, expected_slug: str) -> ProvenanceMatch | None:
    site_packages_dirs = _iter_site_packages(venv_dir)
    # 1. Check *.dist-info/direct_url.json first (structured PEP 610 metadata)
    for sp in site_packages_dirs:
        try:
            entries = sorted(sp.iterdir())
        except OSError:
            continue
        for entry in entries:
            if not entry.is_dir() or not entry.name.endswith(".dist-info"):
                continue
            direct_url = entry / "direct_url.json"
            if not direct_url.is_file():
                continue
            try:
                data = json.loads(direct_url.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            url = data.get("url") if isinstance(data, dict) else None
            if isinstance(url, str) and url.startswith("file://"):
                matched = _candidate_matches_slug(url, expected_slug)
                if matched:
                    return ProvenanceMatch(
                        project_root=matched,
                        source="direct_url.json",
                        evidence=f"{direct_url}: {url}",
                    )

    # 2. Check *.pth files for editable install paths
    for sp in site_packages_dirs:
        try:
            entries = sorted(sp.iterdir())
        except OSError:
            continue
        for entry in entries:
            if not entry.is_file() or entry.suffix != ".pth":
                continue
            try:
                lines = entry.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            for raw_line in lines:
                line = raw_line.strip()
                if not line or line.startswith("#") or line.startswith("import "):
                    continue
                matched = _candidate_matches_slug(line, expected_slug)
                if matched:
                    return ProvenanceMatch(
                        project_root=matched,
                        source="pth",
                        evidence=f"{entry}: {line}",
                    )
    return None


def _probe_pycache_hints(pycache_dir: Path, slug_name: str, expected_slug: str, max_depth: int = 8) -> ProvenanceMatch | None:
    if not pycache_dir.is_dir():
        return None
    stack: list[tuple[Path, int]] = [(pycache_dir, 0)]
    while stack:
        current, depth = stack.pop()
        if depth >= max_depth:
            continue
        try:
            with os.scandir(current) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    child = Path(entry.path)
                    if entry.name == slug_name:
                        rel = child.relative_to(pycache_dir)
                        reconstructed = "/" + rel.as_posix()
                        matched = _candidate_matches_slug(reconstructed, expected_slug)
                        if matched:
                            return ProvenanceMatch(
                                project_root=matched,
                                source="pycache_mirror",
                                evidence=f"{child}",
                            )
                    if depth + 1 < max_depth:
                        stack.append((child, depth + 1))
        except OSError:
            continue
    return None


def default_scan_roots(home: Path | None = None) -> list[Path]:
    root_home = (home or Path.home()).expanduser().resolve()
    candidates = [
        root_home,
        root_home / "Documents",
        root_home / "Documents" / "Projects",
        root_home / "Documents" / "Archive",
        root_home / "Work",
        root_home / "Projects",
        root_home / "Code",
        root_home / "src",
    ]
    unique: list[Path] = []
    seen: set[Path] = set()
    for path in candidates:
        if path.is_dir() and path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def build_live_slug_index(scan_roots: list[Path], max_depth: int = 2) -> dict[str, str]:
    """Scan configured roots to bounded depth and map project_slug(dir) -> resolved path."""
    index: dict[str, str] = {}
    skip_names = {".git", ".jj", "node_modules", ".venv", "venv", "__pycache__", "Library", ".Trash"}

    for root in scan_roots:
        if not root.is_dir():
            continue
        try:
            resolved_root = root.resolve()
        except OSError:
            continue
        index.setdefault(project_slug(str(resolved_root)), str(resolved_root))

        stack: list[tuple[Path, int]] = [(resolved_root, 0)]
        while stack:
            current, depth = stack.pop()
            if depth >= max_depth:
                continue
            try:
                with os.scandir(current) as it:
                    for entry in it:
                        if entry.name.startswith(".") or entry.name in skip_names:
                            continue
                        try:
                            if not entry.is_dir(follow_symlinks=False):
                                continue
                        except OSError:
                            continue
                        child = Path(entry.path)
                        try:
                            resolved_child = child.resolve()
                        except OSError:
                            continue
                        index.setdefault(project_slug(str(resolved_child)), str(resolved_child))
                        if depth + 1 < max_depth:
                            stack.append((resolved_child, depth + 1))
            except OSError:
                continue
    return index


def _container_roots(home: Path | None = None) -> set[Path]:
    root_home = (home or Path.home()).expanduser().resolve()
    names = [
        root_home,
        root_home / "Documents",
        root_home / "Desktop",
        root_home / "Downloads",
        root_home / "Documents" / "Projects",
        root_home / "Projects",
        root_home / "Work",
    ]
    return {p.resolve() for p in names}


def _is_project_root(path: Path, home: Path | None = None) -> bool:
    if not path.is_dir():
        return False
    resolved = path.resolve()
    if resolved in _container_roots(home=home):
        return any((resolved / marker).exists() for marker in MANIFEST_MARKERS)
    return any((resolved / marker).exists() for marker in PROJECT_ROOT_MARKERS)


def _discover_slug_map(base: Path, scope: str) -> dict[str, dict[str, Path]]:
    """Map slug -> {category: path} within the requested scope."""
    if scope not in SUPPORTED_SCOPES:
        raise ValueError(f"error=unknown_scope:{scope}")

    slugs: dict[str, dict[str, Path]] = {}

    def register(category: str, directory: Path, include_symlinks: bool = False) -> None:
        if not directory.is_dir():
            return
        try:
            entries = sorted(directory.iterdir())
        except OSError:
            return
        for entry in entries:
            if not include_symlinks and entry.is_symlink():
                continue
            if not entry.is_symlink() and not entry.is_dir():
                continue
            if parse_slug(entry.name) is None:
                continue
            slugs.setdefault(entry.name, {})[category] = entry

    register("state_python", base / "state" / "python")
    register("python_venv_symlink", base / "state" / "python-venvs", include_symlinks=True)

    if scope == "all":
        register("build_python", base / "build" / "python")
        register("state_node", base / "state" / "node")
        register("build_node", base / "build" / "node")
        register("build_rust", base / "build" / "rust")
        register("history_git", base / "history" / "git")
        register("workspaces", base / "workspaces")
        if base.is_dir():
            try:
                for entry in sorted(base.iterdir()):
                    if entry.name in RESERVED_TOP_DIRS or entry.is_symlink() or not entry.is_dir():
                        continue
                    if parse_slug(entry.name) is not None:
                        slugs.setdefault(entry.name, {})["declutter_root"] = entry
            except OSError:
                pass
    else:
        # In python scope, attach sibling workspaces/<slug> and <base>/<slug> ONLY for slugs
        # already present in state/python or state/python-venvs.
        for slug, mapping in slugs.items():
            ws = base / "workspaces" / slug
            if ws.is_dir() and not ws.is_symlink():
                mapping["workspaces"] = ws
            root_stub = base / slug
            if root_stub.is_dir() and not root_stub.is_symlink():
                mapping["declutter_root"] = root_stub

    return slugs


def _probe_rust_target(rust_dir: Path, expected_slug: str, max_files: int = 24) -> ProvenanceMatch | None:
    """Extract hash-verified project_root from Cargo dep-info (*.d) files under target/."""
    target_dir = rust_dir / "target"
    if not target_dir.is_dir():
        return None
    target_prefix = str(target_dir)
    dep_files: list[Path] = []
    # Check profile dirs (debug, release, custom) and their deps/ subdirs
    try:
        profile_dirs = [p for p in sorted(target_dir.iterdir()) if p.is_dir() and not p.is_symlink()]
    except OSError:
        return None

    for profile in profile_dirs:
        for search_dir in (profile, profile / "deps"):
            if not search_dir.is_dir():
                continue
            try:
                for entry in sorted(search_dir.iterdir()):
                    if entry.is_file() and entry.suffix == ".d":
                        dep_files.append(entry)
                        if len(dep_files) >= max_files:
                            break
            except OSError:
                continue
            if len(dep_files) >= max_files:
                break
        if len(dep_files) >= max_files:
            break

    for d_file in dep_files:
        try:
            text = d_file.read_text(encoding="utf-8", errors="replace")[:65536]
        except OSError:
            continue
        for line in text.splitlines():
            if ":" not in line:
                continue
            _, rhs = line.split(":", 1)
            # Handle Makefile-style escaped spaces (\ ) before splitting
            tokens = re.split(r"(?<!\\)\s+", rhs.strip())
            for raw_tok in tokens:
                tok = raw_tok.replace("\\ ", " ").strip()
                if not tok or tok.startswith(target_prefix):
                    continue
                if not (tok.startswith("/") or (len(tok) >= 3 and tok[1] == ":" and tok[0].isalpha())):
                    continue
                matched = _candidate_matches_slug(tok, expected_slug)
                if matched:
                    return ProvenanceMatch(
                        project_root=matched,
                        source="cargo_depinfo",
                        evidence=f"{d_file}: {tok}",
                    )
    return None


def _resolve_slug_provenance(
    base: Path,
    slug: str,
    slug_name: str,
    category_paths: dict[str, Path],
    live_index: dict[str, str],
) -> ProvenanceMatch | None:
    # 1. Explicit provenance.json under <base>/<slug>/
    prov_file = base / slug / "provenance.json"
    raw_root = _read_json_project_root(prov_file)
    if raw_root:
        matched = _candidate_matches_slug(raw_root, slug)
        if matched:
            return ProvenanceMatch(project_root=matched, source="provenance.json", evidence=str(prov_file))

    # 2. Explicit render-metadata.json under workspaces/<slug>/
    render_meta = base / "workspaces" / slug / "render-metadata.json"
    raw_root = _read_json_project_root(render_meta)
    if raw_root:
        matched = _candidate_matches_slug(raw_root, slug)
        if matched:
            return ProvenanceMatch(project_root=matched, source="render-metadata.json", evidence=str(render_meta))

    # 3. Python venv metadata (direct_url.json, *.pth)
    state_python = category_paths.get("state_python")
    if state_python is not None:
        venv_match = _probe_venv_metadata(state_python / "uv-project-env", slug)
        if venv_match is not None:
            return venv_match

        # 4. Pycache path mirror hints
        pycache_match = _probe_pycache_hints(state_python / "pycache", slug_name, slug)
        if pycache_match is not None:
            return pycache_match

    # 5. Rust Cargo dep-info (*.d) under build/rust/<slug>/target/
    build_rust = category_paths.get("build_rust")
    if build_rust is not None:
        rust_match = _probe_rust_target(build_rust, slug)
        if rust_match is not None:
            return rust_match

    # 6. Live-root hash index
    live_root = live_index.get(slug)
    if live_root is not None:
        return ProvenanceMatch(project_root=live_root, source="live_root_scan", evidence=live_root)

    return None


def scan_dev_local(
    *,
    base: str | Path | None = None,
    scope: str = "python",
    scan_roots: list[Path] | None = None,
    home: Path | None = None,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    resolved_base = resolve_dev_local_base(base=base, env=env)
    roots = scan_roots if scan_roots is not None else default_scan_roots(home=home)
    slug_map = _discover_slug_map(resolved_base, scope=scope)
    live_index = build_live_slug_index(roots) if slug_map else {}

    records: list[SlugRecord] = []
    for slug in sorted(slug_map):
        parsed = parse_slug(slug)
        if parsed is None:
            continue
        slug_name, hash8 = parsed
        cat_paths = slug_map[slug]

        total_size = 0
        total_files = 0
        max_mtime = 0.0
        for p in cat_paths.values():
            size_b, count_f, mtime_f = _measure_path(p)
            total_size += size_b
            total_files += count_f
            if mtime_f > max_mtime:
                max_mtime = mtime_f
        last_modified = (
            datetime.fromtimestamp(max_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if max_mtime > 0.0
            else None
        )

        state_python = cat_paths.get("state_python")
        has_venv = bool(state_python is not None and (state_python / "uv-project-env").is_dir())

        match = _resolve_slug_provenance(resolved_base, slug, slug_name, cat_paths, live_index)
        evidence: list[str] = []
        if match is not None:
            evidence.append(f"{match.source}: {match.evidence}")
            root_path = Path(match.project_root)
            if not root_path.exists():
                status = "orphaned"
                reason = "project_root_missing"
            elif _is_project_root(root_path, home=home):
                status = "live"
                reason = "project_root_exists"
            else:
                status = "review"
                reason = "non_project_root"
        else:
            if total_files == 0 and not has_venv:
                status = "review"
                reason = "unmapped_empty_stub"
            else:
                status = "review"
                reason = "unmapped_with_data"

        records.append(
            SlugRecord(
                slug=slug,
                name=slug_name,
                hash8=hash8,
                status=status,
                reason=reason,
                project_root=match.project_root if match else None,
                provenance_source=match.source if match else None,
                evidence=evidence,
                paths=sorted(str(p) for p in cat_paths.values()),
                categories=sorted(cat_paths.keys()),
                size_bytes=total_size,
                file_count=total_files,
                has_venv=has_venv,
                last_modified=last_modified,
            )
        )

    counts = {"live": 0, "orphaned": 0, "review": 0}
    bytes_by_status = {"live": 0, "orphaned": 0, "review": 0}
    for rec in records:
        counts[rec.status] += 1
        bytes_by_status[rec.status] += rec.size_bytes

    return {
        "schema_version": 1,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dev_local_base": str(resolved_base),
        "scope": scope,
        "scan_roots": [str(r) for r in roots],
        "summary": {
            "total_entries": len(records),
            "counts": counts,
            "bytes": bytes_by_status,
            "total_bytes": sum(bytes_by_status.values()),
            "reclaimable_orphaned_bytes": bytes_by_status["orphaned"],
        },
        "entries": [rec.to_dict() for rec in records],
    }


def select_prune_targets(
    report: dict[str, Any],
    *,
    include_slugs: list[str] | None = None,
    prune_empty_unmapped: bool = False,
) -> list[dict[str, Any]]:
    requested = set(include_slugs or [])
    by_slug = {entry["slug"]: entry for entry in report["entries"]}

    for slug in sorted(requested):
        if slug not in by_slug:
            raise ValueError(f"error=unknown_slug:{slug}")
        if by_slug[slug]["status"] == "live":
            raise ValueError(f"error=refuse_prune_live_slug:{slug}")

    targets: list[dict[str, Any]] = []
    for entry in report["entries"]:
        if entry["status"] == "orphaned":
            targets.append(entry)
        elif entry["slug"] in requested:
            targets.append(entry)
        elif prune_empty_unmapped and entry["status"] == "review" and entry["reason"] == "unmapped_empty_stub":
            targets.append(entry)
    return targets


def _assert_safe_delete_path(target: Path, base: Path) -> None:
    resolved_base = base.resolve()
    # Validate parent containment without dereferencing a final symlink
    parent_resolved = target.parent.resolve()
    try:
        rel_parent = parent_resolved.relative_to(resolved_base)
    except ValueError as exc:
        raise ValueError(f"error=path_outside_dev_local_base:{target}") from exc

    full_rel = rel_parent / target.name
    if full_rel == Path(".") or str(full_rel) in RESERVED_TOP_DIRS:
        raise ValueError(f"error=refuse_delete_protected_path:{target}")
    if len(full_rel.parts) == 2 and full_rel.parts[0] in {"state", "build", "store", "history"}:
        raise ValueError(f"error=refuse_delete_category_dir:{target}")


def prune_entries(
    report: dict[str, Any],
    *,
    include_slugs: list[str] | None = None,
    prune_empty_unmapped: bool = False,
) -> dict[str, Any]:
    base = Path(report["dev_local_base"]).resolve()
    targets = select_prune_targets(
        report,
        include_slugs=include_slugs,
        prune_empty_unmapped=prune_empty_unmapped,
    )

    removed_paths: list[str] = []
    removed_slugs: list[str] = []
    reclaimed_bytes = 0

    for entry in targets:
        slug_removed = False
        for raw_path in entry["paths"]:
            target = Path(raw_path)
            _assert_safe_delete_path(target, base)
            if target.is_symlink() or target.is_file():
                target.unlink()
                removed_paths.append(str(target))
                slug_removed = True
            elif target.is_dir():
                shutil.rmtree(target)
                removed_paths.append(str(target))
                slug_removed = True
        if slug_removed:
            removed_slugs.append(entry["slug"])
            reclaimed_bytes += int(entry["size_bytes"])

    return {
        "dev_local_base": str(base),
        "removed_slugs": removed_slugs,
        "removed_paths": removed_paths,
        "reclaimed_bytes": reclaimed_bytes,
    }


def render_gc_script(
    report: dict[str, Any],
    *,
    include_slugs: list[str] | None = None,
    prune_empty_unmapped: bool = False,
) -> str:
    base = Path(report["dev_local_base"]).resolve()
    targets = select_prune_targets(
        report,
        include_slugs=include_slugs,
        prune_empty_unmapped=prune_empty_unmapped,
    )

    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        f"# Generated by declutter gc ({report['timestamp']})",
        f"# dev_local_base={base}",
        f"# scope={report['scope']}",
        f"# selected_slugs={len(targets)}",
        "",
    ]

    if not targets:
        lines.append("# No orphaned/selected entries to remove.")
        return "\n".join(lines) + "\n"

    for entry in targets:
        root_note = entry["project_root"] or "<unmapped>"
        lines.append(
            f"# {entry['slug']} [{entry['status']}:{entry['reason']}] "
            f"size={_format_bytes(entry['size_bytes'])} root={root_note}"
        )
        for raw_path in entry["paths"]:
            target = Path(raw_path)
            _assert_safe_delete_path(target, base)
            quoted = shlex.quote(str(target))
            if target.is_symlink():
                lines.append(f"rm -f -- {quoted}")
            else:
                lines.append(f"rm -rf -- {quoted}")
        lines.append("")

    return "\n".join(lines)


def render_human(report: dict[str, Any], prune_result: dict[str, Any] | None = None) -> str:
    summary = report["summary"]
    counts = summary["counts"]
    bytes_by_status = summary["bytes"]

    lines = [
        f"Declutter GC Scan ({report['scope']})",
        f"base={report['dev_local_base']}",
        (
            f"total={summary['total_entries']} ({_format_bytes(summary['total_bytes'])} logical) | "
            f"live={counts['live']} ({_format_bytes(bytes_by_status['live'])}) | "
            f"orphaned={counts['orphaned']} ({_format_bytes(bytes_by_status['orphaned'])}) | "
            f"review={counts['review']} ({_format_bytes(bytes_by_status['review'])})"
        ),
        "",
    ]

    for bucket in ("orphaned", "review", "live"):
        bucket_entries = [e for e in report["entries"] if e["status"] == bucket]
        if not bucket_entries:
            continue
        lines.append(f"[{bucket.upper()}] ({len(bucket_entries)})")
        for entry in sorted(bucket_entries, key=lambda e: (-e["size_bytes"], e["slug"])):
            root_info = entry["project_root"] or "<unmapped>"
            mtime_str = entry["last_modified"][:10] if entry.get("last_modified") else "-"
            lines.append(
                f"  - {entry['slug']:<40} {_format_bytes(entry['size_bytes']):>10}  "
                f"{mtime_str:<10}  {entry['reason']}  root={root_info}"
            )
        lines.append("")

    if prune_result is not None:
        lines.append(
            f"Pruned {len(prune_result['removed_slugs'])} slug(s) "
            f"({len(prune_result['removed_paths'])} path(s), "
            f"{_format_bytes(prune_result['reclaimed_bytes'])} reclaimed)."
        )
    elif counts["orphaned"] > 0:
        lines.append(
            "Dry run only. Run with `--gc-script` to inspect a cleanup script "
            "or `--prune` to remove confirmed orphaned entries."
        )

    return "\n".join(lines) + "\n"
