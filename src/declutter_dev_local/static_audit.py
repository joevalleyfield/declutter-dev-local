from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from typing import Any


@dataclass(frozen=True)
class FileEntry:
    path: str
    size_bytes: int
    extension: str


@dataclass(frozen=True)
class StaticAuditReport:
    timestamp: str
    path: str
    tracked_count: int
    tracked_size_bytes: int
    total_file_count: int
    total_size_bytes: int
    untracked_count: int
    untracked_size_bytes: int
    extension_breakdown: dict[str, int]
    files: list[FileEntry]

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "path": self.path,
            "tracked_count": self.tracked_count,
            "tracked_size_bytes": self.tracked_size_bytes,
            "total_file_count": self.total_file_count,
            "total_size_bytes": self.total_size_bytes,
            "untracked_count": self.untracked_count,
            "untracked_size_bytes": self.untracked_size_bytes,
            "extension_breakdown": self.extension_breakdown,
            "files": [
                {"path": f.path, "size_bytes": f.size_bytes, "extension": f.extension}
                for f in self.files
            ],
        }


def _iter_files(root: Path) -> list[tuple[str, int]]:
    rows: list[tuple[str, int]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            full = Path(dirpath) / name
            rel = full.relative_to(root).as_posix()
            try:
                rows.append((rel, full.stat().st_size))
            except OSError:
                # Permission errors and other stat failures are non-fatal for informational scan.
                continue
    return rows


def _git_tracked_files(root: Path) -> set[str]:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=True,
            capture_output=True,
            text=False,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return set()

    if not result.stdout:
        return set()
    return {item.decode("utf-8", errors="replace") for item in result.stdout.split(b"\x00") if item}


def build_static_audit_report(project: str) -> StaticAuditReport:
    root = Path(project).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project}")

    all_files = _iter_files(root)
    tracked = _git_tracked_files(root)

    tracked_count = 0
    tracked_size = 0
    total_size = 0
    untracked_files: list[FileEntry] = []
    ext_counts: Counter[str] = Counter()

    for rel, size in all_files:
        total_size += size
        if rel in tracked:
            tracked_count += 1
            tracked_size += size
            continue

        ext = Path(rel).suffix or "[no_ext]"
        untracked_files.append(FileEntry(path=rel, size_bytes=size, extension=ext))
        ext_counts[ext] += 1

    untracked_files.sort(key=lambda f: f.path)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return StaticAuditReport(
        timestamp=timestamp,
        path=str(root),
        tracked_count=tracked_count,
        tracked_size_bytes=tracked_size,
        total_file_count=len(all_files),
        total_size_bytes=total_size,
        untracked_count=len(untracked_files),
        untracked_size_bytes=sum(f.size_bytes for f in untracked_files),
        extension_breakdown=dict(sorted(ext_counts.items())),
        files=untracked_files,
    )


def write_report(report: StaticAuditReport) -> Path:
    out_dir = Path(report.path) / ".declutter"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"audit-static-{report.timestamp}.json"
    out_file.write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_file


def render_human(report: StaticAuditReport, output_path: Path) -> str:
    lines = [
        f"path={report.path}",
        f"total_files={report.total_file_count}",
        f"total_size_bytes={report.total_size_bytes}",
        f"tracked_count={report.tracked_count}",
        f"tracked_size_bytes={report.tracked_size_bytes}",
        f"untracked_count={report.untracked_count}",
        f"untracked_size_bytes={report.untracked_size_bytes}",
    ]

    for ext, count in report.extension_breakdown.items():
        lines.append(f"ext={ext}\tcount={count}")

    for f in report.files:
        lines.append(f"file={f.path}\tsize={f.size_bytes}\text={f.extension}")

    lines.append(f"report={output_path}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="audit-static", description="Static clutter scan")
    parser.add_argument("project", nargs="?", default=".", help="Project root (default: .)")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = parser.parse_args(argv)

    try:
        report = build_static_audit_report(args.project)
    except FileNotFoundError as exc:
        print(str(exc))
        return 1

    output_path = write_report(report)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    else:
        print(render_human(report, output_path), end="")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
