import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / ".claude" / "hooks" / "guard.py"


@pytest.fixture
def project(tmp_path):
    """A fake project: the guard derives its root from its own location."""
    main = tmp_path / "proj"
    hook = main / ".claude" / "hooks" / "guard.py"
    hook.parent.mkdir(parents=True)
    hook.write_bytes(GUARD.read_bytes())
    (main / ".git").mkdir()
    tree = main / ".claude" / "worktrees" / "wt"
    tree.mkdir(parents=True)
    (tree / ".git").write_text("gitdir: x")
    return main, tree


def run(project, role, tool, **args):
    main, _ = project
    payload = {"tool_name": tool, "tool_input": args, "cwd": str(main)}
    if role:
        payload["agent_type"] = role
    return subprocess.run(
        [sys.executable, str(main / ".claude/hooks/guard.py")],
        input=json.dumps(payload).encode(), capture_output=True,
    ).returncode


@pytest.mark.parametrize("role,where,rel,code", [
    ("control", "main", "docs/STATUS.md", 2),
    ("plan", "main", "docs/STATUS.md", 0),
    ("plan", "main", "app.py", 2),
    ("plan", "main", ".claude/settings.json", 2),
    ("review", "main", "docs/reviews/a.md", 0),
    ("review", "main", "app.py", 2),
    ("recherche", "main", "docs/recherche/a.md", 0),
    ("recherche", "main", "docs/recherche/../../app.py", 2),
    ("umsetzung", "main", "app.py", 2),
    ("umsetzung", "tree", "app.py", 0),
    ("umsetzung", "tree", ".claude/hooks/guard.py", 2),
    ("frontend", "tree", "docs/plaene/x.md", 2),
    ("frontend", "tree", "templates/a.html", 0),
    (None, "main", "app.py", 0),
])
def test_write(project, role, where, rel, code):
    base = project[0] if where == "main" else project[1]
    assert run(project, role, "Write", file_path=str(base / rel)) == code


def test_mytrade_write_blocked_without_role(project):
    assert run(project, None, "Write", file_path=r"C:\Tools\mytrade\app.py") == 2


@pytest.mark.parametrize("role,command,code", [
    (None, "cp a C:/Tools/mytrade/b", 2),
    ("frontend", "ssh dms@lxdms.fritz.box 'cd ~/mytrade && ls'", 2),
    ("frontend", "ssh dms@lxdms.fritz.box 'cd ~/myFutureTrade && ls'", 0),
    ("umsetzung", "ssh dms@lxdms.fritz.box ls", 2),
    ("plan", "git push origin main", 0),
    ("plan", "git push --force origin main", 2),
    ("plan", "git push origin +main", 2),
    ("plan", "git push -u origin feature/x-f", 0),
    ("plan", "git -C . reset --hard HEAD~1", 2),
    ("umsetzung", "git push", 2),
    ("umsetzung", "git commit -m x", 0),
    ("review", "git commit -m x", 2),
    ("review", "git diff main...feature/x", 0),
    ("control", "git status", 0),
])
def test_shell(project, role, command, code):
    assert run(project, role, "Bash", command=command) == code


@pytest.mark.parametrize("tool,args,code", [
    ("Read", {"file_path": "C:/Tools/mytrade/trading/mexc_api.py"}, 0),
    ("Read", {"file_path": "C:/Tools/mytrade/deploy.sh"}, 0),
    ("Read", {"file_path": "C:/Tools/mytrade/app.py"}, 2),
    ("Read", {"file_path": "C:/Tools/tradingSkills/reports/a.md"}, 0),
    ("Read", {"file_path": "C:/Tools/tradingSkills/data/waechter.json"}, 2),
    ("Glob", {"pattern": "C:/Tools/mytrade/**/*.py"}, 2),
    ("Glob", {"pattern": "**/*.py"}, 0),
    ("Write", {"file_path": "C:/Tools/tradingSkills/reports/a.md"}, 2),
])
@pytest.mark.skipif(sys.platform != "win32", reason="Windows paths")
def test_foreign_projects(project, tool, args, code):
    assert run(project, None, tool, **args) == code


def test_worktree_session_cannot_write_main(project):
    main, tree = project
    hook = tree / ".claude" / "hooks" / "guard.py"
    hook.parent.mkdir(parents=True)
    hook.write_bytes(GUARD.read_bytes())
    payload = {"tool_name": "Write", "agent_type": "umsetzung", "cwd": str(tree),
               "tool_input": {"file_path": str(main / "app.py")}}
    done = subprocess.run([sys.executable, str(hook)], input=json.dumps(payload).encode(), capture_output=True)
    assert done.returncode == 2
