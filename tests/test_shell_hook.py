from pathlib import Path
import os
import shutil
import subprocess

import pytest

from declutter_dev_local.env_cli import main as env_cli_main
from declutter_dev_local.shell_hook import render_shell_hook


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("shell,rc", [
    ("bash", ".bashrc"),
    ("zsh", ".zshrc"),
    ("fish", ".config/fish/config.fish"),
    ("sh", ".profile"),
    ("dash", ".profile"),
])
def test_install_replaces_old_hook_and_is_idempotent(tmp_path, monkeypatch, shell, rc):
    config = tmp_path / rc
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(
        "# before\n# >>> declutter shell hook >>>\n"
        "old hook\n# <<< declutter shell hook <<<\n# after\n"
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    installed = []
    for _ in range(2):
        assert env_cli_main(["shell-hook", shell, "--install"]) == 0
        installed.append(config.read_text())
    assert installed[0] == installed[1]
    text = config.read_text()
    assert text.count("# >>> declutter shell hook >>>") == 1
    assert "old hook" not in text
    assert "# before\n# after" in text
    assert "command declutter-env" in text
    assert str(ROOT) not in text


@pytest.mark.skipif(os.name == "nt", reason="POSIX shell hook execution test uses #!/bin/sh stubs")
@pytest.mark.parametrize("shell", ["bash", "zsh", "fish", "sh", "dash"])
def test_hook_activation_preview_dispatch_and_failure(tmp_path, shell):
    executable = shutil.which(shell)
    if executable is None:
        pytest.skip(f"{shell} unavailable")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    commands = {
        "git": '#!/bin/sh\nprintf "%s\\n" "$TEST_PROJECT"\n',
        "python3": "#!/bin/sh\nexit 99\n",
        "declutter-env": """#!/bin/sh
printf '%s\\n' "$@" > "$TEST_ARGS"
printf 'export HOOK_RESULT=activated\\n'
exit "${TEST_FAILURE:-0}"
""",
        "declutter": '#!/bin/sh\nprintf "forwarded:%s\\n" "$*"\n',
    }
    for name, content in commands.items():
        path = bin_dir / name
        path.write_text(content)
        path.chmod(0o755)
    hook = render_shell_hook(shell)
    env = {**os.environ, "PATH": f"{bin_dir}:/usr/bin:/bin",
           "TEST_PROJECT": str(tmp_path / "project with spaces"),
           "TEST_ARGS": str(tmp_path / "args"), "HOOK_RESULT": "unchanged"}
    def run(body, extra=None):
        return subprocess.run([executable, "-c", hook + "\n" + body],
                              env={**env, **(extra or {})}, text=True, capture_output=True)
    result = run('declutter; printf "%s" "$HOOK_RESULT"')
    assert result.returncode == 0, result.stderr
    assert result.stdout == "activated"
    assert (tmp_path / "args").read_text().splitlines() == ["activate", env["TEST_PROJECT"]]
    result = run('declutter --show node; printf "%s" "$HOOK_RESULT"')
    assert result.stdout.endswith("unchanged")
    assert (tmp_path / "args").read_text().splitlines() == ["exports", env["TEST_PROJECT"], "node"]
    result = run("declutter audit --json")
    assert result.stdout == "forwarded:audit --json\n"
    result = run("declutter", {"TEST_FAILURE": "7"})
    assert result.returncode == 7
    result = run('declutter; printf "%s" "$HOOK_RESULT"', {"TEST_FAILURE": "7"})
    assert result.stdout == "unchanged"
