from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class CacheTarget:
    manager: str
    label: str
    path: Path


def _expand(path: str, home: Path) -> Path:
    if path.startswith("~/"):
        return home / path[2:]
    return Path(path)


def discover_cache_targets(home: Path | None = None) -> list[CacheTarget]:
    home = home or Path.home()
    raw = [
        ("npm", "npm_cacache", "~/.npm/_cacache"),
        ("pip", "pip_cache", "~/.cache/pip"),
        ("pip", "pip_local_share", "~/.local/share/pip"),
        ("yarn", "yarn_cache", "~/.cache/yarn"),
        ("pnpm", "pnpm_store", "~/.pnpm-store"),
        ("cargo", "cargo_registry_cache", "~/.cargo/registry/cache"),
        ("cargo", "cargo_registry_src", "~/.cargo/registry/src"),
        ("go", "go_mod_cache", "~/go/pkg/mod/cache"),
    ]
    return [CacheTarget(manager=m, label=l, path=_expand(p, home)) for m, l, p in raw]


def _measure(path: Path) -> dict[str, Any]:
    if not path.exists() or not path.is_dir():
        return {"exists": False, "cache_size_bytes": 0, "file_count": 0, "last_accessed": None}

    total_size = 0
    file_count = 0
    latest_atime = 0.0

    for dirpath, _dirnames, filenames in os.walk(path):
        for name in filenames:
            full = Path(dirpath) / name
            try:
                st = full.stat()
            except OSError:
                continue
            file_count += 1
            total_size += st.st_size
            if st.st_atime > latest_atime:
                latest_atime = st.st_atime

    last_accessed = None
    if latest_atime > 0:
        last_accessed = datetime.fromtimestamp(latest_atime, tz=timezone.utc).isoformat()

    return {
        "exists": True,
        "cache_size_bytes": total_size,
        "file_count": file_count,
        "last_accessed": last_accessed,
    }


def _estimate_rebuild_minutes(size_bytes: int) -> float:
    # Coarse estimate assuming ~50 MB/minute effective fetch/install throughput.
    return round(size_bytes / (50 * 1024 * 1024), 2)


def _estimate_sync_bandwidth_gb_month(size_bytes: int) -> float:
    # Simple monthly estimate for one full sync + one refresh cycle.
    return round((size_bytes * 2) / (1024**3), 2)


def _retention_days(size_bytes: int) -> int:
    if size_bytes >= 5 * 1024**3:
        return 30
    if size_bytes >= 1 * 1024**3:
        return 60
    return 90


def build_analysis(home: Path | None = None) -> dict[str, Any]:
    targets = discover_cache_targets(home)
    entries: list[dict[str, Any]] = []

    for target in targets:
        metrics = _measure(target.path)
        entry = {
            "manager": target.manager,
            "label": target.label,
            "path": str(target.path),
            **metrics,
            "rebuild_time_without_cache_minutes": _estimate_rebuild_minutes(metrics["cache_size_bytes"]),
            "bandwidth_with_sync_gb_month": _estimate_sync_bandwidth_gb_month(metrics["cache_size_bytes"]),
            "recommended_gc_days": _retention_days(metrics["cache_size_bytes"]),
        }
        entries.append(entry)

    return {
        "timestamp": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "home": str((home or Path.home()).resolve()),
        "caches": entries,
    }


def write_markdown_report(payload: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    report = out_dir / "global-caches-report.md"

    lines = [
        "# Global Cache Analysis",
        "",
        f"Generated: {payload['timestamp']}",
        "",
        "## Cache Inventory",
        "",
        "| manager | label | path | exists | size_bytes | file_count | last_accessed | rebuild_min | sync_gb_month | gc_days |",
        "|---|---|---|---:|---:|---:|---|---:|---:|---:|",
    ]

    for row in payload["caches"]:
        lines.append(
            "| {manager} | {label} | `{path}` | {exists} | {cache_size_bytes} | {file_count} | {last_accessed} | {rebuild_time_without_cache_minutes} | {bandwidth_with_sync_gb_month} | {recommended_gc_days} |".format(
                **row
            )
        )

    lines.extend(
        [
            "",
            "## Sync Tradeoffs",
            "",
            "- Larger caches increase sync bandwidth and cross-machine churn.",
            "- Shorter GC windows reduce sync load but can increase cold-start rebuild times.",
            "- Prefer syncing lockfiles/manifests; keep global caches machine-local by default.",
            "",
            "## Suggested Next Step",
            "",
            "Run `./scripts/analyze-global-caches.sh --gc-script` and review generated cleanup plan.",
            "",
        ]
    )

    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def write_gc_script(payload: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    script = out_dir / "global-cache-gc.sh"

    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        "# Generated by analyze-global-caches.sh",
        "",
    ]

    for row in payload["caches"]:
        if not row["exists"]:
            continue
        days = row["recommended_gc_days"]
        path = row["path"]
        lines.append(f"# {row['manager']}:{row['label']} (retention {days}d)")
        lines.append(f"if [[ -d \"{path}\" ]]; then")
        lines.append(f"  find \"{path}\" -type f -mtime +{days} -delete")
        lines.append("fi")
        lines.append("")

    script.write_text("\n".join(lines), encoding="utf-8")
    script.chmod(0o755)
    return script


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="analyze-global-caches", description="Global cache analysis")
    parser.add_argument("--home", default="", help="Override home directory for analysis/testing")
    parser.add_argument("--gc-script", action="store_true", help="Generate cleanup script")
    parser.add_argument("--json", action="store_true", help="Print JSON payload")
    args = parser.parse_args(argv)

    home = Path(args.home).expanduser().resolve() if args.home else Path.home()
    payload = build_analysis(home)

    report_dir = home / ".declutter"
    report_path = write_markdown_report(payload, report_dir)

    if args.gc_script:
        script_path = write_gc_script(payload, report_dir)
        print(f"gc_script={script_path}")

    if args.json:
        import json

        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"report={report_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
