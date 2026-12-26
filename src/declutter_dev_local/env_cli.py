from __future__ import annotations

import argparse
import json
import sys

from .env_audit import render_audit
from .env_exports import exec_in_env, render_activate, render_exports
from .env_render import render_workspace
from .shell_hook import install_shell_hook, render_shell_hook


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="declutter-env", description="Declutter environment export and audit tool")
    sub = p.add_subparsers(dest="command", required=True)

    exports = sub.add_parser("exports", help="Print export statements")
    exports.add_argument("inputs", nargs="*", help="[project] [tech...]")

    activate = sub.add_parser("activate", help='Print mkdir + export statements (for eval "$(...)")')
    activate.add_argument("inputs", nargs="*", help="[project] [tech...]")

    apply_cmd = sub.add_parser("apply", help='Alias of activate (for eval "$(...)")')
    apply_cmd.add_argument("inputs", nargs="*", help="[project] [tech...]")

    render = sub.add_parser("render", help="Render centralized env artifact and local pointer metadata")
    render.add_argument("inputs", nargs="*", help="[project] [tech...]")
    render.add_argument(
        "--target",
        action="append",
        default=[],
        help="Spoke emitter(s): codex, claude, direnv, vscode, all, none (repeatable or comma-separated)",
    )
    render.add_argument("--json", action="store_true", help="Emit JSON metadata")

    exec_cmd = sub.add_parser("exec", help="Run a command under declutter env without shell eval ([project] [tech...] -- <cmd...>)")
    exec_cmd.add_argument("args", nargs=argparse.REMAINDER, help="[project] [tech...] -- <cmd...>")

    audit = sub.add_parser("audit", help="Audit residual transient directories")
    audit.add_argument("project", nargs="?", default=".", help="Project root (default: .)")

    hook = sub.add_parser("shell-hook", help="Print or install the shell hook (zsh, bash, fish, sh, dash)")
    hook.add_argument("shell", nargs="?", default="zsh", help="Target shell (zsh, bash, fish, sh, dash)")
    hook.add_argument("--install", action="store_true", help="Install/update hook in the shell rc file")

    return p


def _render_text(plan: dict[str, str]) -> str:
    return "\n".join(f"{k}={v}" for k, v in plan.items())


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)

    if args.command == "exports":
        try:
            print(render_exports(args.inputs))
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command in {"activate", "apply"}:
        try:
            print(render_activate(args.inputs))
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "audit":
        try:
            code, output = render_audit(args.project)
            print(output, end="")
            return code
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "render":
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

    if args.command == "exec":
        raw = list(args.args)
        if "--" not in raw:
            print("error=missing_exec_command", file=sys.stderr)
            return 2
        sep = raw.index("--")
        inputs = raw[:sep]
        cmd = raw[sep + 1 :]
        try:
            return exec_in_env(inputs, cmd)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    if args.command == "shell-hook":
        try:
            if args.install:
                rc_file = install_shell_hook(args.shell)
                print(f"installed_hook={rc_file}")
            else:
                print(render_shell_hook(args.shell), end="")
            return 0
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
