from __future__ import annotations

from pathlib import Path


HOOK_START = "# >>> declutter shell hook >>>"
HOOK_END = "# <<< declutter shell hook <<<"
SUPPORTED_SHELLS = frozenset({"zsh", "bash", "fish", "sh", "dash"})

_POSIX_HOOK = """# declutter shell hook
declutter() {
  local root output
  local mode="activate"
  case "${1:-}" in
    --show) mode="exports"; shift ;;
    ""|python|python-all|node|rust|tmp|all) ;;
    *) command declutter "$@"; return $? ;;
  esac
  root="$(git rev-parse --show-toplevel 2>/dev/null || pwd -P)"
  if [ "$mode" = "exports" ]; then
    command declutter-env exports "$root" "$@"
  else
    output="$(command declutter-env activate "$root" "$@")" || return $?
    eval "$output"
  fi
}"""

_FISH_HOOK = """# declutter shell hook
function declutter
  set -l mode activate
  if test (count $argv) -gt 0
    switch "$argv[1]"
      case --show
        set mode exports
        set -e argv[1]
      case python python-all node rust tmp all
      case '*'
        command declutter $argv
        return $status
    end
  end
  set -l root (git rev-parse --show-toplevel 2>/dev/null; or pwd -P)
  if test "$mode" = exports
    command declutter-env exports "$root" $argv
  else
    set -l output (command declutter-env activate "$root" $argv)
    or return $status
    eval (string join \\n -- $output)
  end
end"""


def render_shell_hook(shell_name: str = "zsh") -> str:
    if shell_name in {"zsh", "bash", "sh", "dash"}:
        return _POSIX_HOOK + "\n"
    if shell_name == "fish":
        return _FISH_HOOK + "\n"
    raise ValueError(f"error=unknown_shell:{shell_name}")


def shell_rc_path(shell_name: str = "zsh", home: Path | None = None) -> Path:
    root_home = (home or Path.home()).expanduser()
    if shell_name == "zsh":
        return root_home / ".zshrc"
    if shell_name == "bash":
        return root_home / ".bashrc"
    if shell_name == "fish":
        return root_home / ".config" / "fish" / "config.fish"
    if shell_name in {"sh", "dash"}:
        return root_home / ".profile"
    raise ValueError(f"error=unknown_shell:{shell_name}")


def install_shell_hook(shell_name: str = "zsh", home: Path | None = None) -> Path:
    rc_file = shell_rc_path(shell_name, home=home)
    hook = render_shell_hook(shell_name).rstrip("\n")
    rc_file.parent.mkdir(parents=True, exist_ok=True)
    existing = rc_file.read_text(encoding="utf-8") if rc_file.exists() else ""

    kept_lines: list[str] = []
    skipping = False
    for line in existing.splitlines():
        if line == HOOK_START:
            skipping = True
            continue
        if line == HOOK_END:
            skipping = False
            continue
        if not skipping:
            kept_lines.append(line)

    parts = kept_lines + [HOOK_START, hook, HOOK_END]
    rc_file.write_text("\n".join(parts) + "\n", encoding="utf-8")
    return rc_file
