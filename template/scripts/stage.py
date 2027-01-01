#!/usr/bin/env python3
"""The stage: a finished feature, running next to the stable version, for the owner to test. Local only.

  stage.py up 012       load feature 012: its branch where a repo has one, the main branch everywhere else
  stage.py up B-014     the same for a bug fix
  stage.py down         stop what it started and reopen the stable app it had closed
  stage.py status       what is on the stage and whether each part answers

scripts/stage.json says how this project's parts are built and started ("Stage" in docs/orchestration.md).
Everything it makes is in .worktrees/: a checkout per repo, the stage's own data, logs.
"""
import argparse, fcntl, importlib.util, json, os, re, shlex, signal, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "scripts/stage.json"
WORK = ROOT / ".worktrees"
DATA = WORK / "stage-data"
STATE = WORK / "stage-state.json"
WAIT = int(os.environ.get("STAGE_WAIT", 60))  # seconds a part has to answer; slow preparation belongs in "build"
KEYS = {"name", "repo", "copy", "build", "start", "app", "args", "extension", "open", "stop", "check", "replaces"}


class Stop(Exception):
    """A step that failed, in words for the agent."""


def project():
    """({repo tag: path}, {repo tag: main branch}), read by the docs page's script."""
    spec = importlib.util.spec_from_file_location("docs_site", Path(__file__).with_name("docs-site.py"))
    docs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(docs)
    return docs.REPOS, docs.MAIN


def read_config(repos):
    if not CONFIG.exists():
        raise Stop(f'{CONFIG} is missing. Write it as "Stage" in docs/orchestration.md says')
    try:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        parts, env = config["parts"], {k: str(v) for k, v in config.get("env", {}).items()}
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise Stop(f"scripts/stage.json can't be read: {e!r}")
    for p in parts:
        name = p.get("name") or f"a part without a name: {p}"
        if "name" not in p or p.get("repo") not in repos:
            raise Stop(f"scripts/stage.json, {name}: needs a name and a repo from Project facts ({', '.join(repos)}), not {p.get('repo')!r}")
        if p.keys() - KEYS:
            raise Stop(f"scripts/stage.json, {name}: unknown {', '.join(sorted(p.keys() - KEYS))}")
        if len(p.keys() & {"start", "app", "extension"}) > 1:
            raise Stop(f"scripts/stage.json, {name}: use one of start, app and extension")
        if any(Path(f).is_absolute() or ".." in Path(f).parts for f in p.get("copy", [])):
            raise Stop(f"scripts/stage.json, {name}: copy takes files inside the repo, not {p['copy']}")
    if sum("extension" in p for p in parts) > 1:  # ponytail: one browser with one extension, a list when a project has two
        raise Stop("scripts/stage.json: only one part can be an extension")
    return parts, env


# Which code

def git(folder, *args, check=True):
    try:
        r = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300 if check else 30,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except subprocess.TimeoutExpired:
        if check:
            raise Stop(f"git {args[0]} in {folder} took too long")
        return ""
    if check and r.returncode:
        raise Stop(f"git {args[0]} in {folder}: {r.stderr.strip()}")
    return r.stdout.strip() if r.returncode == 0 else ""


def newest(folder, branch):
    """The branch's commit, here or at origin: whichever is ahead. This checkout wins if they went separate ways."""
    here, there = (git(folder, "rev-parse", "--verify", "--quiet", f"{ref}/{branch}^{{commit}}", check=False) for ref in ("refs/heads", "refs/remotes/origin"))
    return there if there and (not here or within(folder, here, there)) else here


def within(folder, old, new):
    return subprocess.run(["git", "-C", str(folder), "merge-base", "--is-ancestor", old, new], capture_output=True).returncode == 0


def choose(wanted, repos, mains):
    """{repo tag: (branch, commit)}: the branch of this feature or fix, or main where there is none or it is merged."""
    prefix = f"{'fix' if wanted.startswith('B-') else 'feature'}/{wanted}-"
    chosen, changed, merged = {}, [], False
    for tag, path in repos.items():
        folder = ROOT / path
        if git(folder, "remote", check=False):
            git(folder, "fetch", "--quiet", "origin", check=False)  # offline: goes on with what is here
        main = newest(folder, mains[tag])
        if not main:
            raise Stop(f"{path} has no branch {mains[tag]} with a commit")
        refs = git(folder, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin").splitlines()
        names = sorted({b for r in refs if (b := re.sub(r"^refs/(heads|remotes/origin)/", "", r)).startswith(prefix)})
        if len(names) > 1:
            raise Stop(f"{path} has several branches for {wanted}: {', '.join(names)}")
        chosen[tag] = (mains[tag], main)
        if names and within(folder, newest(folder, names[0]), main):
            merged = True
        elif names:
            chosen[tag] = (names[0], newest(folder, names[0]))
            changed.append(tag)
    if not changed:
        raise Stop(f"{wanted} is already in main, there is nothing to test" if merged else f"No repo has a branch {prefix}…")
    return chosen, changed


def checkout(tag, folder, commit):
    """The stage's own checkout. It stays between features, so what was built before makes the next build quick."""
    target = WORK / f"stage-{tag}"
    if (target / ".git").exists():
        git(target, "checkout", "--quiet", "--force", "--detach", commit)
    else:
        git(folder, "worktree", "prune")
        git(folder, "worktree", "add", "--quiet", "--detach", str(target), commit)
    return target


# What runs

def processes():
    """[(pid, command line)]"""
    out = subprocess.run(["ps", "-axww", "-o", "pid=,command="], capture_output=True, text=True).stdout
    return [(int(pid), command) for pid, command in (line.split(None, 1) for line in out.splitlines() if len(line.split(None, 1)) == 2)]


def born(pid):
    """When the process started, or "" if it is gone. Tells it from a later one that got the same number."""
    out = subprocess.run(["ps", "-o", "stat=,lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.split(None, 1)
    return out[1].strip() if len(out) == 2 and not out[0].startswith("Z") else ""


def app_pids(app, having=""):
    return [pid for pid, command in processes() if command.startswith(f"{app}/Contents/MacOS/") and having in command and " --type=" not in command]


def quit_app(name, pids):
    """Asks the app to quit, as its menu does, so it can save. Never kills it."""
    for turn in range(30):
        pids = [pid for pid in pids if born(pid)]
        if not pids:
            return
        if turn % 10 == 0:  # again every 5 seconds: once in a while a busy Mac loses the request
            for pid in pids:
                subprocess.run(["osascript", "-l", "JavaScript", "-e", f"ObjC.import('AppKit'); $.NSRunningApplication.runningApplicationWithProcessIdentifier({pid}).terminate"], capture_output=True)
        time.sleep(0.5)
    raise Stop(f"{name} is still open, perhaps with a question on screen")


def test_browser():
    """A Chromium for tests. The ordinary Chrome no longer loads an extension from the command line."""
    found = [Path(os.environ["STAGE_BROWSER"])] if os.environ.get("STAGE_BROWSER") else sorted(
        Path.home().glob("Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app"), key=lambda p: int(re.search(r"chromium-(\d+)", str(p))[1]))
    if not found:
        raise Stop("No test browser for the extension. `npx playwright install chromium` downloads one (ask the owner first)")
    return found[-1]


def launch(part, folder, env, log):
    """Start one part. Returns what down needs to stop it."""
    if "extension" in part or "app" in part:
        if sys.platform != "darwin":
            raise Stop(f'{part["name"]}: "app" and "extension" work on a Mac only, use "start"')
        if "extension" in part:
            app, having, source = test_browser(), f"--user-data-dir={DATA / 'browser'}", folder / part["extension"]
            # The mock keychain keeps macOS from asking for a password. The sign-ins in this profile are only as safe as its folder.
            args = " ".join(map(shlex.quote, [having, f"--load-extension={source}", "--use-mock-keychain", "--password-store=basic",
                                              "--no-first-run", "--no-default-browser-check", part.get("open", "about:blank")]))
        else:
            app, having, source, args = folder / part["app"], "", folder / part["app"], part.get("args", "")
        if not source.exists():
            raise Stop(f"{part['name']}: {source} isn't there after the build")
        # With `open` macOS gives the app its own permissions, not those of the program this script runs in.
        r = subprocess.run(f"open -n {shlex.quote(str(app))}" + (f" --args {args}" if args else ""), shell=True, cwd=folder, env=env, capture_output=True, text=True)
        if r.returncode:
            raise Stop(f"{part['name']} didn't open: {r.stderr.strip()}")
        for _ in range(40):
            if app_pids(app, having):
                break
            time.sleep(0.25)
        return {"app": str(app), "having": having}
    if "start" in part:
        with open(log, "wb") as out:
            process = subprocess.Popen(part["start"], shell=True, cwd=folder, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
        return {"pid": process.pid, "born": born(process.pid), "process": process}
    return {}


def alive(run):
    return bool(app_pids(run["app"], run["having"])) if "app" in run else bool(run["born"]) and born(run["pid"]) == run["born"]


def answers(part, folder, env):
    return subprocess.run(part["check"], shell=True, cwd=folder, env=env, capture_output=True).returncode == 0


def wait_for(part, run, folder, env, log):
    began, steady = time.time(), 0
    while time.time() - began < WAIT:
        code = run["process"].poll() if "process" in run else None
        if code:
            raise Stop(f"{part['name']} stopped with exit code {code}:\n{tail(log)}")
        if "check" in part:
            if answers(part, folder, env):
                return
        elif code == 0 or not run:  # a command that only hands over, such as one for a simulator, or nothing to start
            run["done"] = True
            return
        elif alive(run):
            steady += 1
            if steady > 4:
                return
        time.sleep(0.5)
    raise Stop(f"{part['name']} doesn't answer after {WAIT} seconds" + (f":\n{tail(log)}" if "process" in run else ""))


def tail(log):
    return "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]) if log.exists() else ""


# The commands

def read_state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else None


def save(state):
    clean = {**state, "parts": [{**p, "run": {k: v for k, v in p["run"].items() if k != "process"}} for p in state["parts"]]}
    STATE.write_text(json.dumps(clean, indent=1), encoding="utf-8")


def environment(extra, wanted):
    return {**os.environ, **extra, "STAGE_ID": wanted, "STAGE_DATA": str(DATA)}


def up(wanted):
    if not re.fullmatch(r"\d+|B-\d+", wanted):
        raise Stop(f"Not a feature or bug id: {wanted}. Use 012 or B-014")
    state = read_state()
    if state and state["id"] != wanted:
        raise Stop(f"{state['id']} is on the stage and the owner may be testing it. Run `stage.py down` first if they want {wanted} instead")
    repos, mains = project()
    parts, extra = read_config(repos)
    chosen, changed = choose(wanted, repos, mains)
    if state:
        down()

    WORK.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    DATA.chmod(0o700)  # holds the stage's sign-ins
    env = environment(extra, wanted)
    log = lambda part: WORK / f"stage-{re.sub(r'[^a-z0-9]+', '-', part['name'].lower())}.log"
    folders = {tag: checkout(tag, ROOT / repos[tag], chosen[tag][1]) for tag in {p["repo"] for p in parts}}
    for p in parts:  # all builds first: until they work, the stable app stays open
        for name in p.get("copy", []):
            source, target = ROOT / repos[p["repo"]] / name, folders[p["repo"]] / name
            if not source.is_file():
                raise Stop(f"{p['name']}: {source} is missing")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            target.chmod(0o600)
        if "build" in p:
            print(f"building {p['name']} …", flush=True)
            with open(log(p), "wb") as out:
                code = subprocess.run(p["build"], shell=True, cwd=folders[p["repo"]], env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=out).returncode
            if code:
                raise Stop(f"The build of {p['name']} failed with exit code {code}, full output in {log(p)}:\n{tail(log(p))}")

    state = {"id": wanted, "env": extra, "closed": [], "parts": []}
    save(state)
    try:
        for name in {p["replaces"] for p in parts if "replaces" in p}:
            found = {}
            for pid, command in processes():
                m = re.match(rf"(/.*?/{re.escape(name)}\.app)/Contents/MacOS/", command)
                if m and Path(m[1]).is_dir() and not m[1].startswith(f"{WORK}/stage-"):  # a folder: not a command that only names the app
                    found.setdefault(m[1], []).append(pid)
            for app, pids in found.items():
                quit_app(name, pids)
                state["closed"].append(app)
                save(state)
        for p in parts:
            folder = folders[p["repo"]]
            if "check" in p and answers(p, folder, env):
                raise Stop(f"{p['name']}: its check already passes before it starts, so something else is running there. Use another port in scripts/stage.json")
            branch, commit = chosen[p["repo"]]
            state["parts"].append({**p, "branch": branch, "commit": commit[:7], "folder": str(folder), "run": launch(p, folder, env, log(p))})
            save(state)
            wait_for(p, state["parts"][-1]["run"], folder, env, log(p))
            save(state)
    except BaseException as e:
        try:
            down()
        except Stop as left:
            raise Stop(f"{e}\n{left}")
        raise
    status()
    for tag in set(changed) - folders.keys():
        print(f"Not on the stage: {wanted} also changes {tag}, which has no part in scripts/stage.json")
    if state["closed"]:
        print("Closed until `stage.py down`:", ", ".join(state["closed"]))


def down():
    """Stops everything, even if one part won't. Then the state is kept, so it can be run again."""
    state = read_state()
    if not state:
        print("The stage is empty")
        return
    env, left = environment(state["env"], state["id"]), []
    for p in reversed(state["parts"]):
        run = p["run"]
        try:
            if "stop" in p and subprocess.run(p["stop"], shell=True, cwd=p["folder"], env=env, capture_output=True).returncode:
                raise Stop(f"{p['name']}: its stop command failed")
            if "app" in run:
                quit_app(p["name"], app_pids(run["app"], run["having"]))
            elif "pid" in run and alive(run):
                os.killpg(run["pid"], signal.SIGTERM)
                for _ in range(20):
                    if not alive(run):
                        break
                    time.sleep(0.25)
                else:
                    os.killpg(run["pid"], signal.SIGKILL)  # a command of ours without a window, nothing to save
        except (Stop, OSError) as e:
            left.append((p, e))
    if left:
        state["parts"] = [p for p, _ in reversed(left)]
        save(state)
        raise Stop("Still running: " + "; ".join(str(e) for _, e in left))
    for app in state["closed"]:
        if not app_pids(app) and subprocess.run(["open", "-n", app], capture_output=True).returncode:
            print(f"Couldn't reopen {app}")
    STATE.unlink()


def status():
    """True when everything on the stage answers."""
    state = read_state()
    if not state:
        print("The stage is empty")
        return True
    env, good = environment(state["env"], state["id"]), True
    print(f"On the stage: {state['id']}")
    for p in state["parts"]:
        ok = answers(p, p["folder"], env) if "check" in p else "done" in p["run"] or alive(p["run"])
        good &= ok
        print(f"  {p['name']}: {'answers' if ok else 'DOES NOT ANSWER'}, {p['branch']} {p['commit']}")
    return good


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = ap.add_subparsers(dest="command", required=True)
    commands.add_parser("up").add_argument("id")
    commands.add_parser("down"), commands.add_parser("status")
    a = ap.parse_args()
    WORK.mkdir(exist_ok=True)
    with open(WORK / "stage.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit("Another stage command is running. Wait for it.")
        try:
            if a.command == "up":
                up(a.id)
            elif a.command == "down":
                down()
            elif not status():
                sys.exit(1)
        except Stop as e:
            sys.exit(f"Stopped: {e}")


if __name__ == "__main__":
    main()
