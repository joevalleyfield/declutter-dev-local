from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess

from .planner import build_plan


SUPPORTED_TECHS = {"python", "python-all", "node", "rust", "tmp", "all"}


def parse_project_and_techs(inputs: list[str]) -> tuple[str, list[str]]:
    if not inputs:
        return ".", ["python"]

    if inputs[0] in SUPPORTED_TECHS:
        return ".", inputs

    project = inputs[0]
    techs = inputs[1:] if len(inputs) > 1 else ["python"]
    return project, techs


def resolve_techs(techs: list[str]) -> list[str]:
    resolved: list[str] = []

    def append_unique(item: str) -> None:
        if item not in resolved:
            resolved.append(item)

    for tech in techs:
        if tech == "all":
            append_unique("python-all")
            append_unique("node")
            append_unique("rust")
            append_unique("tmp")
            continue
        if tech in {"python", "python-all", "node", "rust", "tmp"}:
            append_unique(tech)
            continue
        raise ValueError(f"error=unknown_technology:{tech}")

    return resolved


def _emit_base_exports(plan: dict[str, str]) -> list[str]:
    return [
        f'export DECLUTTER_PROJECT_ROOT="{plan["project_root"]}"',
        f'export DECLUTTER_SLUG="{plan["slug"]}"',
        f'export DECLUTTER_BASE="{plan["dev_local_base"]}"',
        f'export DECLUTTER_ROOT="{plan["declutter_root"]}"',
    ]


def _emit_python_minimal_exports(plan: dict[str, str]) -> list[str]:
    state_python = plan["state_python"]
    return [
        f'export PYTHONPYCACHEPREFIX="{state_python}/pycache"',
        f'export PIP_CACHE_DIR="{state_python}/pip-cache"',
        f'export UV_CACHE_DIR="{state_python}/uv-cache"',
        f'export UV_PROJECT_ENVIRONMENT="{state_python}/uv-project-env"',
    ]


def _emit_python_all_exports(plan: dict[str, str]) -> list[str]:
    state_python = plan["state_python"]
    lines = [
        f'export XDG_CACHE_HOME="{state_python}/xdg-cache"',
        f'export XDG_STATE_HOME="{state_python}/xdg-state"',
        f'export XDG_DATA_HOME="{state_python}/xdg-data"',
        "",
    ]
    lines.extend(_emit_python_minimal_exports(plan))
    lines.append(f'export PYTEST_ADDOPTS="-o cache_dir={state_python}/pytest-cache ${{PYTEST_ADDOPTS:-}}"')
    lines.append(f'export MYPY_CACHE_DIR="{state_python}/mypy-cache"')
    lines.append(f'export RUFF_CACHE_DIR="{state_python}/ruff-cache"')
    return lines


def _emit_node_exports(plan: dict[str, str]) -> list[str]:
    state_node = plan["state_node"]
    return [
        f'export npm_config_cache="{state_node}/npm-cache"',
        f'export npm_config_tmp="{state_node}/npm-tmp"',
        f'export npm_config_userconfig="{state_node}/npmrc"',
    ]


def _emit_rust_exports(plan: dict[str, str]) -> list[str]:
    base = plan["dev_local_base"]
    slug = plan["slug"]
    return [
        f'export CARGO_TARGET_DIR="{base}/build/rust/{slug}/target"',
        f'export CARGO_HOME="{base}/store/rust/cargo-home"',
    ]


def _emit_tmp_exports(plan: dict[str, str]) -> list[str]:
    return [f'export TMPDIR="{plan["declutter_root"]}/tmp"']


def _apply_base_override(plan: dict[str, str], env: dict[str, str] | None = None) -> dict[str, str]:
    e = env if env is not None else dict(os.environ)
    override = e.get("DECLUTTER_BASE_OVERRIDE") or e.get("DECLUTTER_BASE")
    if not override:
        return plan

    slug = plan["slug"]
    overridden = dict(plan)
    overridden["dev_local_base"] = override
    overridden["declutter_root"] = f"{override}/{slug}"
    overridden["store_node"] = f"{override}/store/node"
    overridden["state_node"] = f"{override}/state/node/{slug}"
    overridden["build_node"] = f"{override}/build/node/{slug}"
    overridden["state_python"] = f"{override}/state/python/{slug}"
    overridden["build_python"] = f"{override}/build/python/{slug}"
    overridden["history_git"] = f"{override}/history/git/{slug}"
    return overridden


def resolve_plan(project_arg: str, env: dict[str, str] | None = None) -> dict[str, str]:
    project_path = Path(project_arg)
    if not project_path.exists() or not project_path.is_dir():
        raise FileNotFoundError(f"error=invalid_project_path:{project_arg}")

    plan = build_plan(str(project_path.resolve())).to_dict()
    return _apply_base_override(plan, env=env)


def _render_export_lines(inputs: list[str], env: dict[str, str] | None = None) -> tuple[list[str], list[str], dict[str, str]]:
    project_arg, tech_args = parse_project_and_techs(inputs)
    plan = resolve_plan(project_arg, env=env)
    resolved_techs = resolve_techs(tech_args)

    lines = _emit_base_exports(plan)
    for tech in resolved_techs:
        if tech == "python":
            lines.extend(_emit_python_minimal_exports(plan))
        elif tech == "python-all":
            lines.extend(_emit_python_all_exports(plan))
        elif tech == "node":
            lines.extend(_emit_node_exports(plan))
        elif tech == "rust":
            lines.extend(_emit_rust_exports(plan))
        elif tech == "tmp":
            lines.extend(_emit_tmp_exports(plan))
        lines.append("")

    return lines, resolved_techs, plan


def render_exports(inputs: list[str], env: dict[str, str] | None = None) -> str:
    lines, _, _ = _render_export_lines(inputs, env=env)
    return "\n".join(lines)


def render_activate(inputs: list[str], env: dict[str, str] | None = None) -> str:
    lines, resolved_techs, plan = _render_export_lines(inputs, env=env)
    lines.append('mkdir -p "$DECLUTTER_ROOT"')
    provenance_json = json.dumps(
        {
            "project_root": plan["project_root"],
            "slug": plan["slug"],
            "techs": resolved_techs,
        },
        sort_keys=True,
    )
    lines.append(f"printf '%s\\n' {shlex.quote(provenance_json)} > \"$DECLUTTER_ROOT/provenance.json\"")
    for tech in resolved_techs:
        if tech == "python":
            lines.append('mkdir -p "$PYTHONPYCACHEPREFIX" "$PIP_CACHE_DIR" "$UV_CACHE_DIR" "$(dirname "$UV_PROJECT_ENVIRONMENT")"')
        elif tech == "python-all":
            lines.append('mkdir -p "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$XDG_DATA_HOME"')
            lines.append('mkdir -p "$PYTHONPYCACHEPREFIX" "$PIP_CACHE_DIR" "$UV_CACHE_DIR" "$(dirname "$UV_PROJECT_ENVIRONMENT")"')
            lines.append('mkdir -p "$MYPY_CACHE_DIR" "$RUFF_CACHE_DIR"')
        elif tech == "node":
            lines.append('mkdir -p "$npm_config_cache" "$npm_config_tmp" "$(dirname "$npm_config_userconfig")"')
        elif tech == "rust":
            lines.append('mkdir -p "$CARGO_TARGET_DIR" "$CARGO_HOME"')
        elif tech == "tmp":
            lines.append('mkdir -p "$TMPDIR"')
    return "\n".join(lines)


def resolve_env_vars(
    inputs: list[str],
    env: dict[str, str] | None = None,
    *,
    include_base: bool = True,
) -> tuple[dict[str, str], list[str], dict[str, str]]:
    """Return (evaluated_env_vars, resolved_techs, plan) for direct process/config use."""
    project_arg, tech_args = parse_project_and_techs(inputs)
    plan = resolve_plan(project_arg, env=env)
    resolved_techs = resolve_techs(tech_args)
    e = env if env is not None else dict(os.environ)

    values: dict[str, str] = {}
    if include_base:
        values["DECLUTTER_PROJECT_ROOT"] = plan["project_root"]
        values["DECLUTTER_SLUG"] = plan["slug"]
        values["DECLUTTER_BASE"] = plan["dev_local_base"]
        values["DECLUTTER_ROOT"] = plan["declutter_root"]

    state_python = plan["state_python"]
    state_node = plan["state_node"]
    base = plan["dev_local_base"]
    slug = plan["slug"]

    for tech in resolved_techs:
        if tech == "python":
            values["PYTHONPYCACHEPREFIX"] = f"{state_python}/pycache"
            values["PIP_CACHE_DIR"] = f"{state_python}/pip-cache"
            values["UV_CACHE_DIR"] = f"{state_python}/uv-cache"
            values["UV_PROJECT_ENVIRONMENT"] = f"{state_python}/uv-project-env"
        elif tech == "python-all":
            values["XDG_CACHE_HOME"] = f"{state_python}/xdg-cache"
            values["XDG_STATE_HOME"] = f"{state_python}/xdg-state"
            values["XDG_DATA_HOME"] = f"{state_python}/xdg-data"
            values["PYTHONPYCACHEPREFIX"] = f"{state_python}/pycache"
            values["PIP_CACHE_DIR"] = f"{state_python}/pip-cache"
            values["UV_CACHE_DIR"] = f"{state_python}/uv-cache"
            values["UV_PROJECT_ENVIRONMENT"] = f"{state_python}/uv-project-env"
            existing_pytest = e.get("PYTEST_ADDOPTS", "").strip()
            cache_opt = f"-o cache_dir={state_python}/pytest-cache"
            values["PYTEST_ADDOPTS"] = f"{cache_opt} {existing_pytest}".strip()
            values["MYPY_CACHE_DIR"] = f"{state_python}/mypy-cache"
            values["RUFF_CACHE_DIR"] = f"{state_python}/ruff-cache"
        elif tech == "node":
            values["npm_config_cache"] = f"{state_node}/npm-cache"
            values["npm_config_tmp"] = f"{state_node}/npm-tmp"
            values["npm_config_userconfig"] = f"{state_node}/npmrc"
        elif tech == "rust":
            values["CARGO_TARGET_DIR"] = f"{base}/build/rust/{slug}/target"
            values["CARGO_HOME"] = f"{base}/store/rust/cargo-home"
        elif tech == "tmp":
            values["TMPDIR"] = f"{plan['declutter_root']}/tmp"

    return values, resolved_techs, plan


def ensure_env_directories(values: dict[str, str], resolved_techs: list[str], plan: dict[str, str]) -> None:
    """Create declutter directories and write provenance.json without invoking a shell."""
    declutter_root = Path(plan["declutter_root"])
    declutter_root.mkdir(parents=True, exist_ok=True)
    prov_path = declutter_root / "provenance.json"
    prov_payload = (
        json.dumps(
            {
                "project_root": plan["project_root"],
                "slug": plan["slug"],
                "techs": resolved_techs,
            },
            sort_keys=True,
        )
        + "\n"
    )
    if not prov_path.exists() or prov_path.read_text(encoding="utf-8") != prov_payload:
        prov_path.write_text(prov_payload, encoding="utf-8")

    dirs_to_create: list[Path] = []
    for key in (
        "PYTHONPYCACHEPREFIX",
        "PIP_CACHE_DIR",
        "UV_CACHE_DIR",
        "XDG_CACHE_HOME",
        "XDG_STATE_HOME",
        "XDG_DATA_HOME",
        "MYPY_CACHE_DIR",
        "RUFF_CACHE_DIR",
        "npm_config_cache",
        "npm_config_tmp",
        "CARGO_TARGET_DIR",
        "CARGO_HOME",
        "TMPDIR",
    ):
        if key in values:
            dirs_to_create.append(Path(values[key]))
    for parent_key in ("UV_PROJECT_ENVIRONMENT", "npm_config_userconfig"):
        if parent_key in values:
            dirs_to_create.append(Path(values[parent_key]).parent)

    for directory in dirs_to_create:
        directory.mkdir(parents=True, exist_ok=True)


def exec_in_env(inputs: list[str], command: list[str], env: dict[str, str] | None = None) -> int:
    """Universal zero-shell spoke: prepare declutter env and execute command directly."""
    if not command:
        raise ValueError("error=missing_exec_command")
    base_env = dict(os.environ) if env is None else dict(env)
    values, resolved_techs, plan = resolve_env_vars(inputs, env=base_env, include_base=True)
    ensure_env_directories(values, resolved_techs, plan)
    child_env = {**base_env, **values}
    result = subprocess.run(command, env=child_env, check=False)
    return result.returncode
