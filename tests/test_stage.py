#!/usr/bin/env python3
"""Check `stage.py` on a throwaway project with two repos. Run: python3 tests/test_stage.py
Two more parts open windows for a few seconds, so they run only by name: `test_stage.py app` (two small Mac apps)
and `test_stage.py extension` (Playwright's Chromium). The three can run at the same time."""
import json, os, socket, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.request import urlopen

HOME = Path(__file__).resolve().parent.parent
SERVER = """import http.server, sys
text = open("version").read().encode()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(text)
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
"""


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True, text=True).stdout.strip()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def says(port):
    try:
        return urlopen(f"http://127.0.0.1:{port}", timeout=2).read().decode().strip()
    except OSError:
        return None


def commit(repo, text, branch=None):
    if branch:
        git(repo, "switch", "-qc", branch)
    (repo / "version").write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", text)
    git(repo, "switch", "-q", "main")


def project(tmp):
    root = Path(tmp).resolve() / "my demo"  # a space, because real folders have them
    subprocess.run([sys.executable, str(HOME / "new-project.py"), str(root), "--name", "Demo", "--repo", "app:demo-app", "--repo", "api:demo-api"], check=True, capture_output=True)
    for repo in ("demo-app", "demo-api"):
        (root / repo).mkdir(exist_ok=True)
        git(root / repo, "init", "-qb", "main")
        (root / repo / "server.py").write_text(SERVER)
        (root / repo / ".gitignore").write_text("secret.env\nbuilt\n")
        commit(root / repo, f"{repo} stable")
    return root


def stage(root, *args, ok=True):
    r = subprocess.run([sys.executable, str(root / "scripts/stage.py"), *args], capture_output=True, text=True, env={"STAGE_WAIT": "5", **os.environ})
    assert (r.returncode == 0) == ok, f"{args}: exit {r.returncode}\n{r.stdout}{r.stderr}"
    return r.stdout + r.stderr


def configure(root, parts, **more):
    (root / "scripts/stage.json").write_text(json.dumps({"parts": parts, **more}))


def servers(root):
    app, api = free_port(), free_port()
    serve = "exec python3 server.py"
    parts = [{"name": "API", "repo": "api", "start": f"{serve} $API_PORT", "check": "curl -fsS http://127.0.0.1:$API_PORT"},
             {"name": "App", "repo": "app", "build": "cp version built", "start": f"{serve} {app}", "check": f"curl -fsS http://127.0.0.1:{app}"}]
    configure(root, parts, env={"API_PORT": str(api)})
    return app, api, parts


def test_servers(root):
    app_repo, api_repo = root / "demo-app", root / "demo-api"
    assert "stage.json" in stage(root, "up", "012", ok=False), "no config: says what is missing"
    app, api, parts = servers(root)
    try:
        assert "012" in stage(root, "up", "012", ok=False), "no branch for it"

        # The changed part comes from the feature, the other one from main. The owner's checkout isn't touched.
        commit(app_repo, "export v1", "feature/012-export")
        (app_repo / "version").write_text("owner is editing")
        out = stage(root, "up", "012")
        assert (says(app), says(api)) == ("export v1", "demo-api stable"), out
        assert "feature/012-export" in out and "main" in out, out
        assert (app_repo / "version").read_text() == "owner is editing" and git(app_repo, "branch", "--show-current") == "main"
        git(app_repo, "checkout", "-q", "version")
        assert "answers" in stage(root, "status")

        # A fix on the branch: the same command loads it again.
        git(app_repo, "switch", "-q", "feature/012-export")
        (app_repo / "version").write_text("export v2")
        git(app_repo, "commit", "-qam", "v2")
        git(app_repo, "switch", "-q", "main")
        stage(root, "up", "012")
        assert says(app) == "export v2"

        # Another feature doesn't push it off the stage.
        commit(api_repo, "other", "feature/013-other")
        assert "012" in stage(root, "up", "013", ok=False)
        assert says(app) == "export v2"

        # down stops what it started, and only that.
        mine = subprocess.Popen([sys.executable, "server.py", str(free_port())], cwd=app_repo)
        stage(root, "down")
        assert (says(app), says(api)) == (None, None) and mine.poll() is None
        mine.kill(), mine.wait()
        assert "empty" in stage(root, "status") and "empty" in stage(root, "down")

        # Something else answers on the port: it says so instead of taking that for the stage.
        other = subprocess.Popen([sys.executable, "server.py", str(app)], cwd=app_repo)
        for _ in range(50):
            if says(app):
                break
            time.sleep(0.1)
        assert "already" in stage(root, "up", "012", ok=False)
        assert says(app) == "demo-app stable" and says(api) is None, "the other program runs on, the API it had started is stopped"
        other.kill(), other.wait()

        # A failed build names the step, shows its output and leaves nothing running.
        configure(root, [parts[0], {**parts[1], "build": "echo broken-here; exit 3"}], env={"API_PORT": str(api)})
        out = stage(root, "up", "012", ok=False)
        assert "build" in out and "App" in out and "broken-here" in out, out
        assert says(api) is None and "empty" in stage(root, "status")

        # A part that starts but never answers counts as failed.
        configure(root, [{**parts[1], "start": "sleep 30"}])
        assert "answer" in stage(root, "up", "012", ok=False)
        # One that stops with an error says so at once, without the full wait.
        configure(root, [{**parts[1], "start": "echo no-luck; exit 1"}])
        assert "no-luck" in stage(root, "up", "012", ok=False)

        # Without a check, a part counts while it runs, and one that only hands over counts as done.
        configure(root, [{"name": "Runs", "repo": "app", "start": "exec sleep 47"}, {"name": "Hands over", "repo": "app", "start": "true"}, {"name": "Files", "repo": "api"}])
        assert stage(root, "up", "012").count("answers") == 3
        state = json.loads((root / ".worktrees/stage-state.json").read_text())
        os.kill(state["parts"][0]["run"]["pid"], 9)
        time.sleep(0.2)
        assert "Runs: DOES NOT ANSWER" in stage(root, "status", ok=False)
        stage(root, "down")

        # Cleaning up fails too: both problems are told, and down can be run again.
        configure(root, [{**parts[1], "stop": "test -f ../allowed"}, {"name": "Breaks", "repo": "api", "start": "exit 4"}])
        out = stage(root, "up", "012", ok=False)
        assert "code 4" in out and "stop command failed" in out, out
        (root / ".worktrees/allowed").write_text("")
        stage(root, "down")
        assert says(app) is None

        # Files git ignores are copied, and never printed.
        (app_repo / "secret.env").write_text("KEY=do-not-print")
        configure(root, [{**parts[1], "copy": ["secret.env"], "build": "test -f secret.env"}])
        assert "do-not-print" not in stage(root, "up", "012")
        stage(root, "down")
        configure(root, [{**parts[1], "copy": ["../outside"]}])
        assert "outside" in stage(root, "up", "012", ok=False)

        # A branch that is only at origin, and a fix.
        origin = root / "origin.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(app_repo), str(origin)], check=True)
        git(app_repo, "remote", "add", "origin", str(origin))
        clone = root / "elsewhere"
        subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True)
        commit(clone, "fixed elsewhere", "fix/B-014-total")
        git(clone, "push", "-q", "origin", "fix/B-014-total")
        configure(root, [parts[1]])
        stage(root, "up", "B-014")
        assert says(app) == "fixed elsewhere"
        stage(root, "down")

        # Merged at origin, and main here is behind: it uses the newest main and says there is nothing to test.
        git(clone, "merge", "-q", "--no-edit", "fix/B-014-total")
        git(clone, "push", "-q", "origin", "main")
        assert "already in main" in stage(root, "up", "B-014", ok=False)

        # Mistakes in the file are named.
        for wrong, word in (([{"name": "X", "repo": "nope"}], "nope"), ([{**parts[1], "chekc": "true"}], "chekc"), ([{"repo": "app"}], "name")):
            configure(root, wrong)
            assert word in stage(root, "up", "012", ok=False), word
        (root / "scripts/stage.json").write_text("{")
        assert "stage.json" in stage(root, "up", "012", ok=False)
        assert "Not a feature" in stage(root, "up", "../x", ok=False)
    finally:
        subprocess.run([sys.executable, str(root / "scripts/stage.py"), "down"], capture_output=True)


def running(path):
    return f"{path}/Contents/MacOS/" in subprocess.run(["ps", "-axww", "-o", "command="], capture_output=True, text=True).stdout


def test_app(root):
    """The stable app is closed while the stage's copy runs, and opened again afterwards."""
    repo, name = root / "demo-app", f"Stage Test {os.getpid()}"  # its own name, so that two runs don't close each other's app
    make = "osacompile -s -o '{}' -e 'on idle' -e 'return 5' -e 'end idle'"
    stable, copy = root / f"installed/{name}.app", root / f".worktrees/stage-app/built/{name}.app"
    stable.parent.mkdir()
    subprocess.run(make.format(stable), shell=True, check=True)
    commit(repo, "app", "feature/020-app")
    part = {"name": "Mac app", "repo": "app", "build": "mkdir -p built && " + make.format(f"built/{name}.app"), "app": f"built/{name}.app", "args": '-data "$STAGE_DATA"', "replaces": name}
    subprocess.run(["open", "-n", str(stable)], check=True)
    time.sleep(2)
    try:
        assert running(stable)
        configure(root, [{**part, "build": "exit 1"}])
        stage(root, "up", "020", ok=False)
        assert running(stable), "a failed build leaves the stable app alone"
        configure(root, [part])
        out = stage(root, "up", "020")
        assert running(copy) and not running(stable), out
        stage(root, "down")
        time.sleep(2)
        assert running(stable) and not running(copy)
        # The stable app wasn't open: it isn't opened afterwards either.
        subprocess.run(["pkill", "-f", str(stable)])
        time.sleep(1)
        stage(root, "up", "020")
        stage(root, "down")
        time.sleep(2)
        assert not running(stable) and not running(copy)
    finally:
        subprocess.run([sys.executable, str(root / "scripts/stage.py"), "down"], capture_output=True)
        subprocess.run(["pkill", "-f", str(root)])


def test_extension(root):
    """The stage's browser opens with the extension in it, keeps its data, and closes again."""
    repo, port = root / "demo-app", free_port()
    (repo / "ext").mkdir()
    (repo / "ext/manifest.json").write_text(json.dumps({"manifest_version": 3, "name": "Stage test", "version": "1", "permissions": ["storage"],
                                                        "host_permissions": ["http://127.0.0.1/*"], "background": {"service_worker": "sw.js"}}))
    (repo / "ext/sw.js").write_text("(async () => { const {n = 0} = await chrome.storage.local.get('n'); await chrome.storage.local.set({n: n + 1});"
                                    f" await fetch('http://127.0.0.1:{port}/run-' + (n + 1)); }})();")
    commit(repo, "extension", "feature/030-ext")
    log = root / "requests.log"
    with open(log, "wb") as out:
        server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=root / "docs", stdout=out, stderr=out)
    configure(root, [{"name": "Extension", "repo": "app", "extension": "ext", "check": f"grep -q run- '{log}'"}])
    try:
        stage(root, "up", "030")
        assert "run-1" in log.read_text()
        stage(root, "down")
        assert f"--user-data-dir={root}" not in subprocess.run(["ps", "-axww", "-o", "command="], capture_output=True, text=True).stdout
        log.write_text("")
        stage(root, "up", "030")
        assert "run-2" in log.read_text(), "the extension kept its data"
    finally:
        subprocess.run([sys.executable, str(root / "scripts/stage.py"), "down"], capture_output=True)
        server.kill(), server.wait()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        {"servers": test_servers, "app": test_app, "extension": test_extension}[(sys.argv[1:] or ["servers"])[0]](project(tmp))
    print("ok")
