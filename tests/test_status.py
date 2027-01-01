#!/usr/bin/env python3
"""Check `docs-site.py --status` on a throwaway project. Run: python3 tests/test_status.py"""
import subprocess, sys, tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, check=True).stdout


def spec(root, folder, title, status, *lines, tasks=""):
    (root / "features" / folder).mkdir(parents=True, exist_ok=True)
    (root / "features" / folder / "spec.md").write_text("\n".join([f"# {title}", f"Status: {status}", *lines, "", "## Why", ""]), encoding="utf-8")
    if tasks:
        (root / "features" / folder / "tasks.md").write_text(f"# Tasks: {title}\n{tasks}", encoding="utf-8")


def git(root, *args):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "demo"
        run(HOME / "new-project.py", root, "--name", "Demo", "--repo", "app:.")
        board = lambda: run(root / "scripts/docs-site.py", "--status")
        assert "Nothing is planned yet" in board(), board()

        spec(root, "001-sign-in", "001 Sign in", "done", "Repos: app", "Branch: feature/001-sign-in")
        spec(root, "002-old", "002 Old thing", "superseded by [003](../003-pay/spec.md)", "Repos: app")
        spec(root, "003-pay", "003 Payments", "in-progress", "Kind: parent", "Branch: feature/003-pay")
        spec(root, "003-pay/004-api", "004 Payments API", "in-progress", "Repos: app", "Branch: feature/004-api",
             tasks="1. [app] Add it — app done a1b2c3d\n2. [app] Not done yet — app\n3. [app] Test it — app done `b2c3d4e`\n")
        spec(root, "005-export", "005 Export", "ready", "Repos: app")
        spec(root, "006-dark", "006 Dark mode", "draft", "Repos: app")
        spec(root, "007-odd", "007 Odd one", "paused", "Repos: app")
        spec(root, "008-shipped", "008 Shipped", "in-progress", "Repos: app", "Branch: feature/008-shipped")
        (root / "backlog.md").write_text("""# Backlog
## MVP
- [x] BL-01 Dark mode `[app]` — requirements → features/006-dark/
- [ ] BL-02 Weekly summary `[app]` — requirements
- [ ] BL-03 Not ticked `[app]` — requirements → features/005-export/
## Later
- [ ] BL-04 PDF export — proposal
## Won't do (for now)
- [ ] BL-05 Native mobile app `[app]` — proposal
""", encoding="utf-8")
        row = "| B-00{} | bug | It breaks | 2026-12-01 | {} | | |\n"
        (root / "features/001-sign-in/bugs.md").write_text("# Bugs\n" + row.format(1, "open") + row.format(2, "fixed"), encoding="utf-8")
        with (root / "bugs/bugs.md").open("a", encoding="utf-8") as inbox:
            inbox.write(row.format(3, "open"))
        # 008: its PR is on main at origin, the spec still says in progress
        git(root, "checkout", "-q", "-B", "main")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "start")
        git(root, "checkout", "-qb", "feature/008-shipped")
        git(root, "commit", "-qm", "work", "--allow-empty")
        git(root, "checkout", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", "Merge pull request #7 from me/feature/008-shipped", "feature/008-shipped")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")

        out = board()
        print(out)
        groups = {}
        for line in out.splitlines()[2:]:
            if line and not line.startswith(" "):
                name = line
                groups[name] = ""
            elif line:
                groups[name] += line + "\n"

        # 7 specs that count (002 is replaced) and 2 ideas
        assert out.startswith("9 features: 1 done · 2 in progress · 1 merged, not closed · 1 ready to build · 3 planned · 1 paused\n"), out.splitlines()[0]
        assert "003" in groups["In progress"] and "0 of 1 parts done" in groups["In progress"]
        assert "2 of 3 tasks" in groups["In progress"] and "part of 003" in groups["In progress"]
        assert "008" in groups["Merged, not closed"] and "008" not in groups["In progress"]
        assert "005" in groups["Ready to build"]
        planned = groups["Planned"]
        assert planned.index("006") < planned.index("BL-02") < planned.index("BL-04"), planned
        assert "draft spec" in planned and "MVP" in planned and "Later" in planned
        assert not any(x in out for x in ("BL-01", "BL-03", "BL-05")), "an idea is listed twice, or a won't do item is listed"
        assert "001 Sign in" in groups["Done"]
        assert "007" in groups["Paused"]
        assert "002 Old thing (by 003)" in groups["Replaced"]
        assert "Open bugs: 2 (001: 1, inbox: 1)" in out
        assert not (root / "docs.html").exists(), "--status must not build the page"

        run(root / "scripts/docs-site.py")
        assert '"state": "merged"' in (root / "docs.html").read_text(encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
