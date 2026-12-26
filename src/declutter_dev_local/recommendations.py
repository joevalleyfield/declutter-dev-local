from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from .classification import build_classification_report


MODES = ("minimal", "aggressive", "zero")
REPO_ROOT = Path(__file__).resolve().parents[2]


def _detect_technologies(project: Path) -> list[str]:
    tech: list[str] = []
    if (project / "pyproject.toml").exists() or (project / "requirements.txt").exists():
        tech.append("python")
    if (project / "package.json").exists():
        tech.append("node")
    if (project / "Cargo.toml").exists():
        tech.append("rust")
    if (project / "go.mod").exists():
        tech.append("go")
    return tech


def _profile_for_mode(mode: str) -> str:
    if mode == "minimal":
        return "python"
    if mode == "aggressive":
        return "all"
    return "python-all node rust tmp"


def build_recommendation_preview(project_path: str, mode: str) -> dict[str, Any]:
    if mode not in MODES:
        raise ValueError(f"error=unknown_mode:{mode}")

    project = Path(project_path).resolve()
    if not project.exists() or not project.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project_path}")

    classification = build_classification_report(str(project))
    technologies = _detect_technologies(project)
    ephemeral_count = classification.get("summary", {}).get("ephemeral", 0)

    recommendations: list[dict[str, Any]] = [
        {
            "category": "env",
            "action": "activate_profile",
            "strictness": mode,
            "rationale": "mode-selected profile",
            "command": f'eval "$(declutter-env activate . {_profile_for_mode(mode)})"',
        }
    ]

    if ephemeral_count > 0:
        recommendations.append(
            {
                "category": "hygiene",
                "action": "run_audit_static",
                "strictness": mode,
                "rationale": f"detected {ephemeral_count} ephemeral candidates",
                "command": "declutter audit --static .",
            }
        )

    if mode in {"aggressive", "zero"}:
        recommendations.append(
            {
                "category": "hygiene",
                "action": "run_audit_dynamic",
                "strictness": mode,
                "rationale": "aggressive modes should validate write hot-spots",
                "command": 'declutter audit --command "python3 -c \'print(0)\'" .',
            }
        )

    return {
        "project": str(project),
        "mode": mode,
        "technologies": technologies,
        "churn_summary": {
            "total_untracked_files": len(classification.get("files", [])),
            "by_category": classification.get("summary", {}),
        },
        "recommendations": recommendations,
    }


def apply_recommendations(project_path: str, mode: str, payload: dict[str, Any]) -> dict[str, Any]:
    project = Path(project_path).resolve()
    actions: list[dict[str, Any]] = []

    env = dict(os.environ)
    src_path = str(REPO_ROOT / "src")
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{src_path}{os.pathsep}{existing}" if existing else src_path

    for rec in payload["recommendations"]:
        action = rec["action"]
        command: list[str] | None = None
        if action == "activate_profile":
            command = [
                sys.executable,
                "-m",
                "declutter_dev_local.declutter_cli",
                "apply",
                "--mode",
                mode,
                str(project),
            ]
        elif action == "run_audit_static":
            command = [
                sys.executable,
                "-m",
                "declutter_dev_local.declutter_cli",
                "audit",
                "--static",
                str(project),
            ]
        elif action == "run_audit_dynamic":
            command = [
                sys.executable,
                "-m",
                "declutter_dev_local.declutter_cli",
                "audit",
                "--command",
                "python3 -c 'print(0)'",
                str(project),
            ]

        if command is None:
            actions.append({"action": action, "status": "skipped", "reason": "unmapped_action"})
            continue

        result = subprocess.run(command, cwd=project, env=env, capture_output=True, text=True, check=False)
        actions.append(
            {
                "action": action,
                "status": "ok" if result.returncode == 0 else "error",
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        )

    return {
        "project": str(project),
        "mode": mode,
        "actions": actions,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="recommend", description="Generate declutter recommendations")
    parser.add_argument("project", nargs="?", default=".", help="Project root (default: .)")
    parser.add_argument("--strict", default="minimal", help="minimal|aggressive|zero")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--apply", action="store_true", help="Execute mapped recommendations")
    args = parser.parse_args(argv)

    try:
        payload = build_recommendation_preview(args.project, args.strict)
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc))
        return 1

    if args.apply:
        apply_result = apply_recommendations(args.project, args.strict, payload)
        if args.json:
            print(json.dumps(apply_result, indent=2, sort_keys=True))
        else:
            print(f"project={apply_result['project']}")
            print(f"strictness={apply_result['mode']}")
            print(f"applied_actions={len(apply_result['actions'])}")
            for row in apply_result["actions"]:
                print(f"action={row['action']}\tstatus={row['status']}\texit_code={row.get('exit_code', 0)}")
        return 0 if all(row["status"] != "error" for row in apply_result["actions"]) else 1

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"project={payload['project']}")
        print(f"strictness={payload['mode']}")
        print(f"recommendation_count={len(payload['recommendations'])}")
        for rec in payload["recommendations"]:
            print(
                f"recommendation={rec['action']}\tcategory={rec['category']}\tstrictness={rec['strictness']}\tcommand={rec['command']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
