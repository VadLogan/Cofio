#!/usr/bin/env python3
"""Show the framework's version, or update it from its repository.

  workflow.py            installed version, newest version, and the version of the project in this folder
  workflow.py update     get the newest version and install it
  workflow.py share      what the project in this folder improved in the agents and commands
  workflow.py share "<title>" [file ...]     send that to the framework's repository as a pull request
"""
import importlib.util, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = "template/.claude/workflow-version"


def git(*args):
    r = subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True, timeout=60)
    return r.returncode == 0, (r.stdout if r.returncode == 0 else r.stderr).strip()


def share(project, upstream, title, only):
    spec = importlib.util.spec_from_file_location("new_project", HERE / "new-project.py")
    np = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(np)
    base = np.base_commit(project)
    if not base:
        sys.exit("Can't tell which framework version this project came from. Run new-project.py --update there first.")
    unknown = set(only) - set(np.PROCESS)
    if unknown:
        sys.exit(f"Not framework files: {', '.join(sorted(unknown))}")

    changes, conflicts = {}, []
    for p in only or np.PROCESS:
        mine, before, now = (project / p).read_bytes() if (project / p).exists() else None, np.at(base, p), np.at(upstream, p)
        if mine is None or before is None or now is None or mine in (before, now):
            continue
        result, conflict = np.merge(mine, before, now)
        if conflict:
            conflicts.append(p)
        elif result != now:
            changes[p] = result
    if conflicts:
        sys.exit("The framework changed the same lines meanwhile: " + ", ".join(conflicts) + "\nUpdate this project first, then share.")
    if not changes:
        print("nothing to share: this project has no improvements the framework lacks")
        return

    with tempfile.TemporaryDirectory() as d:
        tree = Path(d) / "tree"
        branch = "improve/" + (re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:50].strip("-") or "change")
        ok, error = git("worktree", "add", "--quiet", "--detach", str(tree), upstream)
        if not ok:
            sys.exit(error)

        def tgit(*args, show=False):
            r = subprocess.run(["git", "-C", str(tree), *args], capture_output=not show, text=True)
            if r.returncode:
                sys.exit(f"git {args[0]} failed:\n{r.stderr or ''}")
            return (r.stdout or "").strip()

        try:
            for p, data in changes.items():
                (tree / "template" / p).write_bytes(data)
            if not title:
                tgit("--no-pager", "diff", "--no-color", show=True)
                print("\nto send it: workflow.py share \"<title>\"")
                return
            number = (tree / FILE).read_text().strip().split(".")
            number = ".".join([*number[:-1], str(int(number[-1]) + 1)])
            (tree / FILE).write_text(number + "\n")
            if git("ls-remote", "--exit-code", "--heads", "origin", branch)[0]:
                sys.exit(f"{branch} exists in the repository already. Use another title.")
            tgit("commit", "--quiet", "-am", f"{number}: {title}")
            tgit("push", "--quiet", "origin", f"HEAD:refs/heads/{branch}")
            print(f"pushed {branch}: {', '.join(changes)}")
            main_name = upstream.partition("/")[2]
            if shutil.which("gh"):
                r = subprocess.run(["gh", "pr", "create", "--base", main_name, "--head", branch, "--title", title,
                                    "--body", "Changes: " + ", ".join(changes)], cwd=tree, capture_output=True, text=True)
                if r.returncode == 0:
                    print("pull request:", r.stdout.strip())
                    return
                print("gh couldn't open the pull request:", r.stderr.strip())
            url = re.sub(r"^(?:ssh://)?git@([^:/]+)[:/]", r"https://\1/", re.sub(r"\.git$", "", git("remote", "get-url", "origin")[1]))
            print("open the pull request here:", f"{url}/-/merge_requests/new?merge_request%5Bsource_branch%5D={branch}" if "gitlab" in url
                  else f"{url}/compare/{main_name}...{branch}?expand=1")
        finally:
            git("worktree", "remove", "--force", str(tree))


def main():
    sharing = sys.argv[1:2] == ["share"]
    if not sharing and sys.argv[1:] not in ([], ["version"], ["update"]):
        sys.exit(__doc__)
    update = sys.argv[1:] == ["update"]
    current = (HERE / FILE).read_text().strip()
    if not sharing:
        print(f"installed: {current} ({git('rev-parse', '--short', 'HEAD')[1]})")
    project = next((p / ".claude/workflow-version" for p in (Path.cwd(), *Path.cwd().parents)
                    if (p / ".claude/workflow-version").exists() and HERE not in (p, *p.parents)), None)
    if sharing and not project:
        sys.exit("Run this in a project that uses the framework.")
    if project and not sharing:
        print(f"project:   {project.read_text().split()[0]} in {project.parent.parent}")

    ok, upstream = git("rev-parse", "--abbrev-ref", "@{upstream}")
    if not ok:
        sys.exit(f"newest:    unknown, {HERE} isn't connected to a repository. Connect it once:\n"
                 f"  git -C {HERE} remote add origin <address>\n  git -C {HERE} push -u origin main")
    ok, error = git("fetch", "--quiet")
    if not ok:
        sys.exit(f"newest:    unknown, the repository can't be reached:\n{error}")
    if sharing:
        return share(project.parent.parent, upstream, sys.argv[2].strip() if len(sys.argv) > 2 else "", sys.argv[3:])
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
