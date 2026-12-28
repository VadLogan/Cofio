#!/usr/bin/env python3
"""Show the framework's version, or update it from its repository.

  workflow.py            installed version, newest version, and the version of the project in this folder
  workflow.py update     get the newest version and install it
"""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = "template/.claude/workflow-version"


def git(*args):
    r = subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True, timeout=60)
    return r.returncode == 0, (r.stdout if r.returncode == 0 else r.stderr).strip()


def main():
    if sys.argv[1:] not in ([], ["version"], ["update"]):
        sys.exit(__doc__)
    update = sys.argv[1:] == ["update"]
    current = (HERE / FILE).read_text().strip()
    print(f"installed: {current} ({git('rev-parse', '--short', 'HEAD')[1]})")
    project = next((p / ".claude/workflow-version" for p in (Path.cwd(), *Path.cwd().parents)
                    if (p / ".claude/workflow-version").exists() and HERE not in (p, *p.parents)), None)
    if project:
        print(f"project:   {project.read_text().strip()} in {project.parent.parent}")

    ok, upstream = git("rev-parse", "--abbrev-ref", "@{upstream}")
    if not ok:
        sys.exit(f"newest:    unknown, {HERE} isn't connected to a repository. Connect it once:\n"
                 f"  git -C {HERE} remote add origin <address>\n  git -C {HERE} push -u origin main")
    ok, error = git("fetch", "--quiet")
    if not ok:
        sys.exit(f"newest:    unknown, the repository can't be reached:\n{error}")
    ok, newest = git("show", f"{upstream}:{FILE}")
    behind, ahead = (int(git("rev-list", "--count", r)[1]) for r in (f"HEAD..{upstream}", f"{upstream}..HEAD"))
    print(f"newest:    {newest if ok else 'no version file'} ({git('rev-parse', '--short', upstream)[1]})")
    if ahead:
        print(f"{ahead} commits here are not in the repository yet")
    if not behind:
        print("up to date")
        return
    print(f"\nnew, {behind} commits:\n" + git("log", "--format=- %s", f"HEAD..{upstream}")[1])
    if not update:
        print("\nto update: workflow.py update")
        return

    if git("status", "--porcelain")[1]:
        sys.exit(f"\nnot updated: {HERE} has uncommitted changes. Commit or undo them first.")
    if ahead:
        sys.exit(f"\nnot updated: both sides have new commits. Combine them first: git -C {HERE} pull --rebase")
    ok, error = git("merge", "--ff-only", "--quiet", upstream)
    if not ok:
        sys.exit(f"\nnot updated:\n{error}")
    print(f"\nupdated: {current} → {(HERE / FILE).read_text().strip()}\n", flush=True)
    sys.exit(subprocess.run([sys.executable, str(HERE / "install.py")]).returncode)


if __name__ == "__main__":
    main()
