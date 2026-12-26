from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .classification import build_classification_report, render_human as render_classification_human, write_report
from .dynamic_audit import main as dynamic_audit_main
from .env_audit import collect_residual_paths, render_audit
from .env_exports import exec_in_env, render_activate
from .mode import main as mode_main
from .shell_hook import install_shell_hook, render_shell_hook
from .state_gc import (
    default_scan_roots,
    prune_entries,
    render_gc_script,
    render_human as render_gc_human,
    scan_dev_local,
)
from .static_audit import build_static_audit_report, render_human as render_static_human, write_report as write_static_report


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="declutter", description="Declutter unified CLI")
    sub = p.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit")
    audit.add_argument("--static", action="store_true")
    audit.add_argument("--watch", action="store_true")
    audit.add_argument("--json", action="store_true")
    audit.add_argument("--command", dest="audit_command", default="")
    audit.add_argument("--poll-seconds", type=float, default=1.0)
    audit.add_argument("project", nargs="?", default=".")

    classify = sub.add_parser("classify")
    classify.add_argument("--json", action="store_true")
    classify.add_argument("project", nargs="?", default=".")

    report = sub.add_parser("report")
    report.add_argument("--json", action="store_true")
    report.add_argument("project", nargs="?", default=".")

    mode = sub.add_parser("mode")
    mode.add_argument("mode")
    mode.add_argument("path", nargs="?", default=None)
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--apply", action="store_true")

    apply_cmd = sub.add_parser("apply")
    apply_cmd.add_argument("--mode", default="minimal")
    apply_cmd.add_argument("project", nargs="?", default=".")

    gc = sub.add_parser("gc", help="Scan and safely prune orphaned dev.local state and uv venvs")
    gc.add_argument("--scope", choices=("python", "all"), default="python")
    gc.add_argument("--base", default="", help="Override dev.local base directory")
    gc.add_argument("--scan-root", action="append", default=[], help="Additional root directory to scan for live repos")
    gc.add_argument("--json", action="store_true", help="Emit JSON report")
    gc.add_argument("--include-slug", action="append", default=[], help="Explicitly include a review slug for pruning/script")
    gc.add_argument(
        "--prune-empty-unmapped",
        action="store_true",
        help="Also include unmapped empty stub directories in prune/script output",
    )
    gc_action = gc.add_mutually_exclusive_group()
    gc_action.add_argument("--prune", action="store_true", help="Delete confirmed orphaned (and explicitly included) entries")
    gc_action.add_argument(
        "--gc-script",
        nargs="?",
        const="-",
        default=None,
        help="Emit reviewable bash cleanup script (stdout if no path given, or write to file)",
    )

    hook = sub.add_parser("shell-hook", help="Print or install the shell hook (zsh, bash, fish, sh, dash)")
    hook.add_argument("shell", nargs="?", default="zsh", help="Target shell (zsh, bash, fish, sh, dash)")
    hook.add_argument("--install", action="store_true", help="Install/update hook in the shell rc file")

    exec_cmd = sub.add_parser("exec", help="Run a command under declutter env ([project] [tech...] -- <cmd...>)")
    exec_cmd.add_argument("args", nargs=argparse.REMAINDER, help="[project] [tech...] -- <cmd...>")

    return p


def _render_audit_json(project: str) -> tuple[int, str]:
    root, residuals = collect_residual_paths(project)
    payload = {
        "project": root,
        "status": "clean" if not residuals else "residuals_found",
        "residuals": residuals,
    }
    return (0 if not residuals else 1), json.dumps(payload, indent=2) + "\n"


def _run_audit(args: argparse.Namespace) -> int:
    project = args.project
    if args.watch:
        argv = [project, "--watch", "--poll-seconds", str(args.poll_seconds)]
        return dynamic_audit_main(argv)
    if args.audit_command:
        argv = [project, "--command", args.audit_command]
        return dynamic_audit_main(argv)
    if args.static:
        report = build_static_audit_report(project)
        out_path = write_static_report(report)
        print(render_static_human(report, out_path), end="")
        return 0
    if args.json:
        code, out = _render_audit_json(project)
        print(out, end="")
        return code

    report = build_static_audit_report(project)
    out_path = write_static_report(report)
    print(render_static_human(report, out_path), end="")
    code, out = render_audit(project)
    print(out, end="")
    return code


def _run_classify(args: argparse.Namespace) -> int:
    try:
        payload = build_classification_report(args.project)
    except FileNotFoundError as exc:
        print(str(exc))
        return 1
    out_path = write_report(payload)
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(render_classification_human(payload, out_path), end="")
    return 0


def _run_report(args: argparse.Namespace) -> int:
    project = str(Path(args.project).resolve())
    try:
        class_payload = build_classification_report(project)
    except FileNotFoundError as exc:
        print(str(exc))
        return 1
    write_report(class_payload)
    audit_code, audit_out = _render_audit_json(project)
    audit_payload = json.loads(audit_out)

    if args.json:
        payload = {
            "project": project,
            "classification": class_payload,
            "audit": audit_payload,
        }
        print(json.dumps(payload, indent=2))
        return audit_code

    out_path = write_report(class_payload)
    print("Declutter Report")
    print("===============")
    print(render_classification_human(class_payload, out_path), end="")
    code, out = render_audit(project)
    print(out, end="")
    return code


def _run_mode(args: argparse.Namespace) -> int:
    argv: list[str] = [args.mode]
    if args.path is not None:
        argv.append(args.path)
    if args.json:
        argv.append("--json")
    if args.apply:
        argv.append("--apply")
    return mode_main(argv)


def _run_apply(args: argparse.Namespace) -> int:
    mode = args.mode
    if mode not in {"minimal", "aggressive", "zero"}:
        print(f"error=unknown_mode:{mode}")
        return 1
    techs = {
        "minimal": ["python"],
        "aggressive": ["all"],
        "zero": ["python-all", "node", "rust", "tmp"],
    }[mode]
    print(render_activate([args.project, *techs]))
    return 0


def _run_gc(args: argparse.Namespace) -> int:
    scan_roots = default_scan_roots()
    for extra in args.scan_root:
        extra_path = Path(extra).expanduser().resolve()
        if extra_path not in scan_roots:
            scan_roots.append(extra_path)

    try:
        report = scan_dev_local(
            base=args.base or None,
            scope=args.scope,
            scan_roots=scan_roots,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.gc_script is not None:
        try:
            script_text = render_gc_script(
                report,
                include_slugs=args.include_slug,
                prune_empty_unmapped=args.prune_empty_unmapped,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2

        if args.gc_script == "-":
            print(script_text, end="")
        else:
            out_path = Path(args.gc_script).expanduser().resolve()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(script_text, encoding="utf-8")
            out_path.chmod(0o755)
            print(f"gc_script={out_path}")
        return 0

    prune_result = None
    if args.prune:
        try:
            prune_result = prune_entries(
                report,
                include_slugs=args.include_slug,
                prune_empty_unmapped=args.prune_empty_unmapped,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2

    if args.json:
        payload = dict(report)
        if prune_result is not None:
            payload["prune"] = prune_result
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(render_gc_human(report, prune_result=prune_result), end="")
    return 0


def _run_shell_hook(args: argparse.Namespace) -> int:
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


def _run_exec(args: argparse.Namespace) -> int:
    raw = list(args.args)
    if "--" not in raw:
        print("error=missing_exec_command", file=sys.stderr)
        return 2
    sep = raw.index("--")
    try:
        return exec_in_env(raw[:sep], raw[sep + 1 :])
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "audit":
        return _run_audit(args)
    if args.command == "classify":
        return _run_classify(args)
    if args.command == "report":
        return _run_report(args)
    if args.command == "mode":
        return _run_mode(args)
    if args.command == "apply":
        return _run_apply(args)
    if args.command == "gc":
        return _run_gc(args)
    if args.command == "shell-hook":
        return _run_shell_hook(args)
    if args.command == "exec":
        return _run_exec(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
