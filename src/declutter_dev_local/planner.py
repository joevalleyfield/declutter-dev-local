from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import hashlib
import os


@dataclass(frozen=True)
class Plan:
    project_root: str
    slug: str
    dev_local_base: str
    declutter_root: str
    store_node: str
    state_node: str
    build_node: str
    state_python: str
    build_python: str
    history_git: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def normalize_windows_path(path: str) -> str:
    if len(path) >= 3 and path[0] == "/" and path[2] == "/" and path[1].isalpha():
        return f"{path[1].upper()}:/{path[3:]}"
    return path


def path_hash8(path: str) -> str:
    return hashlib.md5(path.encode("utf-8")).hexdigest()[:8]


def project_slug(project_root: str) -> str:
    root = str(Path(project_root).resolve())
    name = Path(root).name
    return f"{name}_{path_hash8(root)}"


def detect_dev_local_base(env: dict[str, str] | None = None, os_name: str | None = None) -> str:
    e = env if env is not None else dict(os.environ)
    on_windows = (os_name or os.name) == "nt" or (e.get("OSTYPE", "").startswith(("msys", "cygwin", "win32")))

    if on_windows:
        local = e.get("LOCALAPPDATA", "/c/Users/user/AppData/Local")
        return normalize_windows_path(f"{local}/dev.local")
    return str(Path.home() / "Library" / "Caches" / "dev.local")


def build_plan(project_root: str, env: dict[str, str] | None = None, os_name: str | None = None) -> Plan:
    root = str(Path(project_root).resolve())
    slug = project_slug(root)
    base = detect_dev_local_base(env=env, os_name=os_name)

    return Plan(
        project_root=root,
        slug=slug,
        dev_local_base=base,
        declutter_root=f"{base}/{slug}",
        store_node=f"{base}/store/node",
        state_node=f"{base}/state/node/{slug}",
        build_node=f"{base}/build/node/{slug}",
        state_python=f"{base}/state/python/{slug}",
        build_python=f"{base}/build/python/{slug}",
        history_git=f"{base}/history/git/{slug}",
    )
