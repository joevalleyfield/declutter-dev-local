from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import time
from typing import Any


@dataclass(frozen=True)
class FileSnapshot:
    size: int
    mtime_ns: int


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _snapshot(root: Path) -> dict[str, FileSnapshot]:
    items: dict[str, FileSnapshot] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".declutter"}]
        for name in filenames:
            full = Path(dirpath) / name
            rel = str(full.relative_to(root))
            try:
                st = full.stat()
            except OSError:
                continue
            items[rel] = FileSnapshot(size=st.st_size, mtime_ns=st.st_mtime_ns)
    return items


def _build_events(before: dict[str, FileSnapshot], after: dict[str, FileSnapshot]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []

    before_keys = set(before)
    after_keys = set(after)

    for path in sorted(after_keys - before_keys):
        snap = after[path]
        events.append(
            {
                "path": path,
                "type": "create",
                "size": snap.size,
                "size_delta": snap.size,
                "timestamp": _now_iso(),
            }
        )

    for path in sorted(before_keys - after_keys):
        snap = before[path]
        events.append(
            {
                "path": path,
                "type": "delete",
                "size": 0,
                "size_delta": -snap.size,
                "timestamp": _now_iso(),
            }
        )

    for path in sorted(before_keys & after_keys):
        b = before[path]
        a = after[path]
        if b.mtime_ns == a.mtime_ns and b.size == a.size:
            continue
        events.append(
            {
                "path": path,
                "type": "modify",
                "size": a.size,
                "size_delta": a.size - b.size,
                "timestamp": _now_iso(),
            }
        )

    return events


def _summary(events: list[dict[str, Any]]) -> dict[str, int]:
    created = sum(1 for e in events if e["type"] == "create")
    modified = sum(1 for e in events if e["type"] == "modify")
    deleted = sum(1 for e in events if e["type"] == "delete")
    total_bytes = sum(max(0, int(e["size_delta"])) for e in events)
    return {
        "total_events": len(events),
        "files_created": created,
        "files_modified": modified,
        "files_deleted": deleted,
        "total_bytes": total_bytes,
    }


def run_dynamic_audit(project: str, command: str) -> tuple[int, dict[str, Any]]:
    root = Path(project).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project}")
    if not command.strip():
        raise ValueError("error=missing_command")

    before = _snapshot(root)
    started_at = _now_iso()
    proc = subprocess.run(shlex.split(command), cwd=root, capture_output=True, text=True, check=False)
    finished_at = _now_iso()
    after = _snapshot(root)

    events = _build_events(before, after)
    report = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "started_at": started_at,
        "completed_at": finished_at,
        "path": str(root),
        "command": command,
        "command_exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "events": events,
        "summary": _summary(events),
    }
    return 0, report


def watch_dynamic_audit(project: str, poll_seconds: float) -> int:
    root = Path(project).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project}")

    stop = False

    def _handle_sigint(_sig: int, _frame: Any) -> None:
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, _handle_sigint)

    prev = _snapshot(root)
    print(f"watching={root}")
    print(f"poll_seconds={poll_seconds}")

    while not stop:
        time.sleep(poll_seconds)
        cur = _snapshot(root)
        events = _build_events(prev, cur)
        for event in events:
            print(f"event={event['type']}\tpath={event['path']}\tsize={event['size']}")
        prev = cur

    print("watch_stopped=signal_interrupt")
    return 0


def write_report(report: dict[str, Any]) -> Path:
    root = Path(report["path"])
    out_dir = root / ".declutter"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"audit-dynamic-{report['timestamp']}.json"
    out_file.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_file


def render_human(report: dict[str, Any], output_path: Path) -> str:
    lines = [
        f"path={report['path']}",
        f"command={report['command']}",
        f"command_exit_code={report['command_exit_code']}",
    ]

    summary = report["summary"]
    lines.append(f"total_events={summary['total_events']}")
    lines.append(f"files_created={summary['files_created']}")
    lines.append(f"files_modified={summary['files_modified']}")
    lines.append(f"files_deleted={summary['files_deleted']}")
    lines.append(f"total_bytes={summary['total_bytes']}")

    for e in report["events"]:
        lines.append(
            f"event={e['type']}\tpath={e['path']}\tsize={e['size']}\tsize_delta={e['size_delta']}"
        )

    lines.append(f"report={output_path}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="audit-dynamic", description="Dynamic clutter monitor")
    parser.add_argument("project", nargs="?", default=".", help="Project root (default: .)")
    parser.add_argument("--command", default="", help="Command to run and monitor")
    parser.add_argument("--watch", action="store_true", help="Watch filesystem in polling mode")
    parser.add_argument("--poll-seconds", type=float, default=1.0, help="Polling interval for --watch")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args(argv)

    try:
        if args.watch:
            return watch_dynamic_audit(args.project, args.poll_seconds)

        _, report = run_dynamic_audit(args.project, args.command)
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc))
        return 1

    out_path = write_report(report)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_human(report, out_path), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
