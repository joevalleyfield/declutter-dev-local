from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .env_exports import render_activate, render_exports
from .env_audit import render_audit
from .planner import build_plan
from .env_render import render_workspace


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="declutterctl", description="Declutter policy planner")
    sub = p.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="Create a declutter plan for a project")
    plan.add_argument("project", nargs="?", default=".", help="Project root (default: .)")
    plan.add_argument("--json", action="store_true", help="Emit JSON")

    env = sub.add_parser("env", help="Environment export and audit commands")
    env_sub = env.add_subparsers(dest="env_command", required=True)

    exports = env_sub.add_parser("exports", help="Print export statements")
    exports.add_argument("inputs", nargs="*", help="[project] [tech...]")
    activate = env_sub.add_parser("activate", help='Print mkdir + export statements (for eval "$(...)")')
    activate.add_argument("inputs", nargs="*", help="[project] [tech...]")
    render = env_sub.add_parser("render", help="Render centralized env artifact and local pointer metadata")
    render.add_argument("inputs", nargs="*", help="[project] [tech...]")
    render.add_argument(
        "--target",
        action="append",
        default=[],
        help="Spoke emitter(s): codex, claude, direnv, vscode, all, none",
    )
    render.add_argument("--json", action="store_true", help="Emit JSON metadata")
    audit = env_sub.add_parser("audit", help="Audit residual transient directories")
    audit.add_argument("project", nargs="?", default=".", help="Project root (default: .)")

    return p


def _render_text(plan: dict[str, str]) -> str:
    return "\n".join(f"{k}={v}" for k, v in plan.items())


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)

    if args.command == "plan":
        root = str(Path(args.project).resolve())
        plan = build_plan(root).to_dict()
        if args.json:
            print(json.dumps(plan, indent=2, sort_keys=True))
        else:
            print(_render_text(plan))
        return 0

    if args.command == "env" and args.env_command == "exports":
        try:
            print(render_exports(args.inputs))
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "env" and args.env_command == "activate":
        try:
            print(render_activate(args.inputs))
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "env" and args.env_command == "audit":
        try:
            code, output = render_audit(args.project)
            print(output, end="")
            return code
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "env" and args.env_command == "render":
        try:
            result = render_workspace(args.inputs, targets=args.target or None)
            if args.json:
                print(json.dumps(result, indent=2, sort_keys=True))
            else:
                print(_render_text(result))
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
