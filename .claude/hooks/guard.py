"""PreToolUse guard: enforces the role boundaries described in CLAUDE.md.

Best effort only: shell commands are matched by pattern, not sandboxed.
Exit code 2 blocks the tool call and shows stderr to Claude.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# In a worktree session this file lives in <main>/.claude/worktrees/<name>/.claude/hooks.
MAIN = ROOT.parents[2] if ROOT.parent.name == "worktrees" and ROOT.parents[1].name == ".claude" else ROOT
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
READ_TOOLS = {"Read", "Grep", "Glob"}

# Roles that may only write below these paths (relative to their checkout).
WRITE_PATHS = {
    "control": (),
    "plan": ("docs/", "CLAUDE.md", "README.md", "VERSION"),
    "review": ("docs/reviews/",),
    "recherche": ("docs/recherche/",),
}
WORKTREE_ROLES = {"umsetzung", "frontend"}
# Governance files: a building role must not loosen its own rules.
PROTECTED = (".claude/", "CLAUDE.md", "docs/plaene/", "docs/STATUS.md", "docs/entscheidungen.md")

MYTRADE = re.compile(r"tools[\\/]+mytrade\b|(~|\$HOME|/home/dms)/mytrade\b|\bmytrade\.service\b", re.I)
# Foreign projects: only these parts may be read (lower case, relative to the project).
FOREIGN = {
    "mytrade": ("trading/mexc_api.py", "deploy.sh", "deploy/"),
    "tradingskills": ("reports/", "vorschlaege/", "docs/"),
}
SSH = re.compile(r"(^|[\s;&|(\"'])(ssh|scp|sftp|rsync)(\.exe)?\s", re.I)
GIT = r"\bgit\b[^;&|\n]*?\s"
FORCE = re.compile(GIT + r"push\b[^;&|\n]*(\s--force|\s-f\b|\s\+\S)|" + GIT + r"reset\b[^;&|\n]*--hard", re.I)
MERGE_PUSH = re.compile(GIT + r"(push|merge|rebase)\b", re.I)
COMMIT = re.compile(GIT + r"commit\b", re.I)


def checkout_of(path):
    """Return (checkout root, is_worktree) for a path, or (None, False)."""
    for parent in (path, *path.parents):
        marker = parent / ".git"
        if marker.exists():
            return parent, marker.is_file()
    return None, False


def under(rel, allowed):
    return any(rel.startswith(a) if a.endswith("/") else rel == a for a in allowed)


def check_read(target, cwd):
    path = Path(target or cwd)
    path = (path if path.is_absolute() else Path(cwd) / path).resolve()
    text = path.as_posix().lower()
    for name, allowed in FOREIGN.items():
        found = re.search(rf"/tools/{name}(/|$)", text)
        if found and not under(text[found.end():].rstrip("/") + ("/" if path.is_dir() else ""), allowed):
            return f"Aus {name} darf nur gelesen werden: {', '.join(allowed)}"
    return None


def check_write(role, target, cwd):
    path = Path(target)
    path = (path if path.is_absolute() else Path(cwd) / path).resolve()
    if re.search(r"[\\/]tools[\\/](mytrade|tradingskills)[\\/]", str(path), re.I):
        return "In mytrade und tradingSkills wird nie geschrieben."
    if role not in WRITE_PATHS and role not in WORKTREE_ROLES:
        return None
    if MAIN not in path.parents and not checkout_of(path)[1]:
        # Outside the project (scratchpad, memory): not a role matter.
        return None
    top, is_worktree = checkout_of(path)
    rel = path.relative_to(top or MAIN).as_posix()
    if role in WORKTREE_ROLES:
        if not is_worktree:
            return f"Die Rolle {role} arbeitet nur im eigenen Worktree, nicht im Hauptordner."
        if under(rel, PROTECTED):
            return f"{rel} gehört zu den Projektregeln und Plänen. Die Rolle {role} ändert das nicht."
        return None
    if not under(rel, WRITE_PATHS[role]):
        return f"Die Rolle {role} darf {rel} nicht schreiben."
    return None


def check_shell(role, command):
    if MYTRADE.search(command):
        return "Zugriff auf mytrade per Shell ist gesperrt. Erlaubt ist nur das Read-Werkzeug für MEXC-Anbindung und Deploy-Dateien."
    if FORCE.search(command):
        return "push --force und reset --hard sind in diesem Projekt gesperrt."
    if role in WRITE_PATHS or role in WORKTREE_ROLES:
        if role != "frontend" and SSH.search(command):
            return "SSH nutzt nur die Rolle frontend."
        if role != "plan" and MERGE_PUSH.search(command):
            return "Merge, Rebase und Push macht nur die Rolle plan."
        if role in ("control", "review", "recherche") and COMMIT.search(command):
            return f"Die Rolle {role} committet nicht, das macht plan."
    return None


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    role = data.get("agent_type") or ""
    tool = data.get("tool_name", "")
    args = data.get("tool_input") or {}
    reason = None
    if tool in WRITE_TOOLS:
        target = args.get("file_path") or args.get("notebook_path") or ""
        reason = check_write(role, target, data.get("cwd") or str(ROOT))
    elif tool in READ_TOOLS:
        # An absolute Glob pattern can point outside the project as well.
        pattern = args.get("pattern", "") if tool == "Glob" else ""
        fixed = re.split(r"[*?\[{]", pattern)[0]
        target = fixed if Path(fixed).is_absolute() else args.get("file_path") or args.get("path")
        reason = check_read(target, data.get("cwd") or str(ROOT))
    elif tool in SHELL_TOOLS:
        reason = check_shell(role, args.get("command", ""))
    if reason:
        sys.stderr.buffer.write(f"Gesperrt: {reason}\n".encode("utf-8"))
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # fail closed: a broken guard must not go unnoticed
        sys.stderr.write(f"guard.py failed: {exc!r}\n")
        sys.exit(2)
