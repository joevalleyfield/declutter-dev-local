from declutter_dev_local.planner import (
    build_plan,
    normalize_windows_path,
    path_hash8,
    project_slug,
)


def test_normalize_windows_path_msys_style() -> None:
    assert normalize_windows_path("/c/Users/tim/AppData/Local") == "C:/Users/tim/AppData/Local"


def test_normalize_windows_path_passthrough() -> None:
    assert normalize_windows_path("C:/Users/tim/AppData/Local") == "C:/Users/tim/AppData/Local"


def test_path_hash8_is_stable() -> None:
    assert path_hash8("/tmp/example") == path_hash8("/tmp/example")
    assert len(path_hash8("/tmp/example")) == 8


def test_project_slug_shape() -> None:
    slug = project_slug("/tmp/my-project")
    assert slug.startswith("my-project_")
    assert len(slug.split("_", 1)[1]) == 8


def test_build_plan_unix_base() -> None:
    plan = build_plan("/tmp/my-project", env={}, os_name="posix")
    assert plan.store_node.endswith("/store/node")
    assert "/state/python/" in plan.state_python


def test_build_plan_windows_base() -> None:
    env = {"LOCALAPPDATA": "/c/Users/tim/AppData/Local", "OSTYPE": "msys"}
    plan = build_plan("/tmp/my-project", env=env, os_name="nt")
    assert plan.dev_local_base == "C:/Users/tim/AppData/Local/dev.local"
