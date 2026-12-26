from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import fnmatch
import json
from pathlib import Path
import subprocess
from typing import Any

from .static_audit import build_static_audit_report


RULES_FILE = Path(__file__).resolve().parents[2] / "docs" / "contracts" / "classification-rules-v1.json"


@dataclass(frozen=True)
class Classification:
    path: str
    category: str
    reason: str
    confidence: float


def _load_rules() -> list[dict[str, Any]]:
    payload = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    return payload.get("rules", [])


def _is_gitignored(project_root: Path, rel_path: str) -> bool:
    try:
        result = subprocess.run(
            ["git", "-C", str(project_root), "check-ignore", "-q", "--", rel_path],
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return False
    return result.returncode == 0


def _has_rebuild_context(project_root: Path) -> bool:
    markers = ("requirements.txt", "pyproject.toml", "package.json", "Cargo.toml", "go.mod")
    return any((project_root / marker).exists() for marker in markers)


def _classify_path(project_root: Path, rel_path: str, rules: list[dict[str, Any]]) -> Classification:
    if _is_gitignored(project_root, rel_path):
        return Classification(
            path=rel_path,
            category="ephemeral",
            reason="matches rule: in .gitignore",
            confidence=0.85,
        )

    for rule in rules:
        if fnmatch.fnmatch(rel_path, rule["pattern"]):
            return Classification(
                path=rel_path,
                category=rule["category"],
                reason=rule["reason"],
                confidence=float(rule["confidence"]),
            )

    if _has_rebuild_context(project_root):
        return Classification(
            path=rel_path,
            category="ephemeral",
            reason="rebuildable context markers present (lockfile/project manifest)",
            confidence=0.6,
        )

    return Classification(path=rel_path, category="artifact", reason="default fallback", confidence=0.4)


def build_classification_report(project: str) -> dict[str, Any]:
    root = Path(project).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project}")

    audit = build_static_audit_report(str(root))
    rules = _load_rules()

    results = [_classify_path(root, f.path, rules) for f in audit.files]

    summary: dict[str, int] = {}
    for item in results:
        summary[item.category] = summary.get(item.category, 0) + 1

    return {
        "timestamp": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "path": str(root),
        "summary": summary,
        "files": [
            {
                "path": item.path,
                "category": item.category,
                "reason": item.reason,
                "confidence": round(item.confidence, 2),
            }
            for item in results
        ],
    }


def write_report(payload: dict[str, Any]) -> Path:
    root = Path(payload["path"])
    out_dir = root / ".declutter"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"classify-{payload['timestamp']}.json"
    out_file.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out_file


def render_human(payload: dict[str, Any], out_path: Path) -> str:
    lines = [f"path={payload['path']}"]
    for category, count in sorted(payload["summary"].items()):
        lines.append(f"category={category}\tcount={count}")
    for row in payload["files"]:
        lines.append(
            f"file={row['path']}\tcategory={row['category']}\tconfidence={row['confidence']}\treason={row['reason']}"
        )
    lines.append(f"report={out_path}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="classify", description="Rules-based clutter classification")
    parser.add_argument("project", nargs="?", default=".", help="Project root (default: .)")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = parser.parse_args(argv)

    try:
        payload = build_classification_report(args.project)
    except FileNotFoundError as exc:
        print(str(exc))
        return 1

    out_path = write_report(payload)
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(render_human(payload, out_path), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
