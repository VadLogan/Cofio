#!/usr/bin/env python3
"""Check the data behind docs.html, and its map, features and ideas if Node is installed. Run: python3 tests/test_docs_page.py"""
import json, re, shutil, subprocess, tempfile
from pathlib import Path
from test_status import HOME, git, run, spec

CONNECTIONS = """# How it connects

## Places
| Place | Where |
| --- | --- |
| On your Mac | this machine |
| AWS, Frankfurt | cloud |
| Nobody lives here | cloud |

## Parts
| Part | Kind | Product | Place | Code | What it does |
| --- | --- | --- | --- | --- | --- |
| Mac app | desktop app | Swift app | On your Mac | `app` | Shows the list |
| Library | database | SQLite | On your Mac | | Keeps the pages |
| Sync API | entry point | Amazon API Gateway | AWS, Frankfurt | `api` | Lets requests in |
| Lists | database | Amazon DynamoDB | AWS, Frankfurt | `api` | Who saved what |
| Page files | files | Amazon S3 | AWS, Frankfurt | `api-repo/` | Text and pictures |
| Email delivery | messages | Postmark | | | Brings the email |
| Oven | toaster | Acme | Kitchen | | Unknown kind and place |

## Connections
| From | To | What goes over it | How |
| --- | --- | --- | --- |
| Mac app | Library | saves pages | SQL |
| Mac app | Sync API | new pages | HTTPS |
| Sync API | Lists | changes the list | AWS SDK |
| Sync API | Page files | stores pages | AWS SDK |
| Sync API | Email delivery | the finished email | HTTPS |
| Mac app | Nowhere | not a part | HTTPS |

## What happens
### Save a page
1. The Mac app keeps it. (Mac app → Library)
2. It sends a copy, and the list changes. (Mac app → Sync API, Sync API → Lists)
3. Done (nothing moves)
4. Wrong. (Library → Lists)
"""

BACKLOG = """# Backlog

## MVP
- [ ] BL-03 Sync the list (after features/002-done/) and keep it safe; nothing is lost `[app]` `[api]` — contract 5.4, 7, 001
- [x] BL-01 Read pages `[app]` — proposal → features/002-done/
- [ ] BL-02 Dark mode `[app]` — proposal

## Later
- [ ] BL-04 Export <b>all</b> — contract

## Won't do (for now)
- [ ] BL-05 Phone app `[app]` — proposal
"""
CONTRACT = """# contract
First sentence.

## 5. Talk
### 5.4 Messages
Each message has a number.
```
# not a heading
```
The last line of it.
### 5.5 Errors
An error has a code.

## 7. Storage
BL-02 waits for this.
"""


def page_data(root):
    out = run(root / "scripts/docs-site.py")
    page = (root / "docs.html").read_text(encoding="utf-8")
    data, _ = json.JSONDecoder().raw_decode(page, page.index("const D = ") + len("const D = "))
    assert "/*MAP*/" not in page and "/*MARKED*/" not in page
    assert not re.search(r"(src|href)=\"https?://(?!www\.w3\.org)", page.split("const D = ")[0]), "the page must work offline"
    return out, data


def layout(the_map):
    """Every part has its own spot, each place is one piece of ground, and the same file gives the same map."""
    js = HOME / "template/scripts/docs-map.js"
    code = f"const m = require({json.dumps(str(js))}), d = {json.dumps(the_map)}; console.log(JSON.stringify([m.layout(d), m.layout(d)]))"
    one, two = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert one == two, "the layout changes between two runs"
    spots = [tuple(s) for s in one["at"]]
    assert len(set(spots)) == len(the_map["parts"]), "two parts on one spot"
    for place in the_map["places"]:
        cells = {s for s, p in zip(spots, the_map["parts"]) if p["place"] == place["name"]}
        todo, seen = [next(iter(cells))], set()
        while todo:
            x, y = todo.pop()
            if (x, y) in cells - seen:
                seen.add((x, y))
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        assert seen == cells, f"{place['name']} is in pieces"
    for line, way in zip(the_map["lines"], one["ways"]):
        assert all(a[0] == b[0] or a[1] == b[1] for a, b in zip(way, way[1:])), "a line leaves the ground's directions"
    return one


def legend(the_map):
    """The legend is pinned inside the map's own box, so a panel opening below the map can't push it over the panel."""
    js = HOME / "template/scripts/docs-map.js"
    code = (f"const m = require({json.dumps(str(js))}), el = {{ querySelectorAll: () => [], querySelector: () => ({{}}) }};"
            f"m.show(el, {json.dumps(the_map)}, 'all', () => {{}}); console.log(el.innerHTML)")
    html = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout
    board = html[html.index('<div class="board">'):]
    depth = 0
    for tag in re.finditer(r"<(/?)div\b", board):
        depth += -1 if tag[1] else 1
        if not depth:
            break
    assert 'class="kinds"' in board[:tag.start()] and 'class="info"' not in board[:tag.start()], "the legend and the panel share a box"
    assert ".board{position:relative}" in (HOME / "template/scripts/docs-site.html").read_text(encoding="utf-8")


def render(page, data, hash, box):
    """The HTML the page puts into a box, for this data and address."""
    start = page.index("const D = ") + len("const D = ")
    _, end = json.JSONDecoder().raw_decode(page, start)
    stub = """const els = {}, el = () => ({ classList: { remove() {}, toggle() {} }, setAttribute() {}, querySelector: () => el(), querySelectorAll: () => [], textContent: 'x', getBoundingClientRect: () => ({ top: 0 }) });
      const document = { querySelector: s => els[s] ??= el(), querySelectorAll: () => [], getElementById: () => null, createTreeWalker: () => ({ nextNode: () => false }) }, NodeFilter = {}, location = { hash: HASH }, scrollTo = () => {}, innerWidth = 1200, innerHeight = 800, addEventListener = () => {};"""
    changed = page[:start] + json.dumps(data).replace("<", "\\u003c") + page[end:]
    code = stub.replace("HASH", json.dumps(hash)) + "\n".join(re.findall(r"<script>(.*?)</script>", changed, re.S)) + f"\nconsole.log(els[{json.dumps(box)}].innerHTML)"
    code = f"require('vm').runInNewContext({json.dumps(code)}, {{ console, URLSearchParams }})"  # like a browser: no module, no require
    return subprocess.run(["node", "-"], input=code, capture_output=True, text=True, check=True).stdout


def ideas(page, data):
    """Ideas stand in order of priority, and each one opens on a page that says what is in it."""
    ranks = lambda html: re.findall(r'class="rank"[^>]*>(\d+)<.*?href="#idea/(BL-\d+)"', html)
    html = render(page, data, "#ideas", "#list")
    assert ranks(html) == [("1", "BL-03"), ("2", "BL-02"), ("3", "BL-04")], ranks(html)
    assert 'href="#idea/BL-01"' in html and 'href="#idea/BL-05"' in html, "a started or refused idea can't be opened"
    assert ranks(render(page, data, "#ideas?q=dark", "#list")) == [("2", "BL-02")], "a search changes the priority"

    one = render(page, data, "#idea/BL-03", "#main")
    for text in ("Sync the list", "Nothing is lost", "Number 1 of 3", "Mac app, Sync API", "contract 5.4, 7, 001", "/feature new BL-03",
                 "5.4 Messages", "Each message has a number.", "# not a heading", "The last line of it.", "7. Storage"):
        assert text in one, (text, one)
    assert "An error has a code" not in one, "the next section got in"
    dark = render(page, data, "#idea/BL-02", "#main")
    assert "#docs/contract.md?q=BL-02" in dark, "a document that mentions the idea is not listed"
    assert "Nothing more is written down" in render(page, data, "#idea/BL-05", "#main")
    assert "Became a feature" in render(page, data, "#idea/BL-01", "#main") and "/feature new" not in render(page, data, "#idea/BL-01", "#main")
    whole = render(page, data, "#idea/BL-04", "#main")
    assert 'href="#docs/contract.md"' in whole and "<b>all" not in whole, whole


def feature_list(page, data):
    """Features are a list with a section per app, and the newest comes first, also among those finished on one day."""
    done = next(x for x in data["features"] if x["group"] == "done")
    make = lambda i, repos, day: {**done, "id": i, "title": f"Feature {i}", "parent": "", "merged": [], "repos": repos, "updated": day}
    some = [make("101", ["app"], "2026-12-30"), make("102", ["api"], "2026-12-29"), make("103", ["app"], "2026-12-30"), make("104", ["app", "api"], "2026-12-31"), make("105", ["app"], "2027-01-01"), make("106", [], "2026-12-28")]

    def show(features, hash="#features"):
        html = render(page, {**data, "features": features, "bugs": []}, hash, "#list")
        assert "grid" not in html, "features stand side by side"
        return re.findall(r"<h3>(.*?) <small>|>Feature (\d+)</a>", html)

    flat = lambda found: [a or b for a, b in found]
    assert flat(show(some)) == ["Mac app", "105", "103", "101", "Sync API", "102", "Mac app and Sync API", "104", "No app", "106"], show(some)
    assert flat(show(some, "#features?app=api")) == ["Sync API", "102", "Mac app and Sync API", "104"]
    assert flat(show([x for x in some if x["repos"] == ["app"]])) == ["105", "103", "101"], "one app needs no sections"
    assert flat(show([{**x, "group": "built"} for x in some[:3]])) == ["Mac app", "103", "101", "Sync API", "102"]


def apps(page, data):
    """Each app says what it is, what works, what comes and how it looks, and the page says how the apps work together."""
    done = next(x for x in data["features"] if x["id"] == "002")
    some = [{**done, "id": "101", "title": "First", "repos": ["app"], "updated": "2026-12-01", "folder": "features/101-first", "screens": ["app-main-window.png", "app-settings.png"]},
            {**done, "id": "102", "title": "Second", "repos": ["app", "api"], "updated": "2026-12-02", "folder": "features/102-second", "screens": ["app-main-window.png"]},
            {**done, "id": "103", "title": "Third", "repos": ["app"], "updated": "2026-12-03", "folder": "features/103-third", "screens": ["app-secret.png"], "state": "in-progress", "group": "turn"}]
    data = {**data, "features": some, "bugs": []}
    everything = render(page, data, "#features", "#apps")
    cards = everything.split('<article class="card">')[1:]
    assert len(cards) == 2, "not one card per app"
    mac, api = cards
    for text in ("Mac app</a></h2>", "<dt>Its job</dt><dd>The reading list, all windows</dd>", "<dt>Today</dt><dd>Shows the list</dd>", "2 done, 1 waiting for you, 2 ideas to come",
                 "features/102-second/screens/app-main-window.png", "Sync the list", "Dark mode", "#features?app=app"):
        assert text in mac, (text, mac)
    assert "Its job" not in api and "Lets requests in" in api, "a TODO in Project facts reached the page"
    how = everything.split("How they work together")[1]
    for text in ("Mac app → Sync API", "New pages", "HTTPS", "Save a page, step by step", "It sends a copy, and the list changes.", "#connects?v=flow:0"):
        assert text in how, (text, how)
    assert "Library" not in how and "Lists" not in how, "a connection inside one app is listed between the apps"

    one = render(page, data, "#features?app=app", "#apps")
    for text in ("The reading list, all windows", "What it works with", "To <a href=\"#connects?v=part:1\">Library</a>", "features/101-first/screens/app-settings.png", "<figcaption>Main window</figcaption>"):
        assert text in one, (text, one)
    assert "101-first/screens/app-main-window.png" not in one, "an old picture of the same screen is shown"
    assert "app-secret" not in one, "a picture of unfinished work is shown as today's app"
    server = render(page, data, "#features?app=api", "#apps")
    assert "What is under the hood" in server and "Who saved what" in server and "How it looks" not in server, server
    to_come = render(page, data, "#features?app=app", "#list")
    assert "Still to come <small>2</small>" in to_come and "#idea/BL-05" not in to_come and "#idea/BL-01" not in to_come, to_come

    bare = [{**x, "screens": []} for x in some]
    assert 'Add pictures of the Mac app' in render(page, {**data, "features": bare}, "#features?app=app", "#apps")
    no_map = render(page, {**data, "map": None}, "#features", "#apps")
    assert ">App</a></h2>" in no_map and "Write docs/connections.md" in no_map, no_map
    assert render(page, data, "#features?q=first", "#apps").strip() == "", "a search shows the cards above its results"
    assert render(page, {**data, "features": some[:1], "backlog": []}, "#features", "#apps").strip() == "", "a project with one app needs no cards"


def how_to(page, data):
    """What the owner asked before has its own shelf, says whether it was tried, and the search finds it by the words they used."""
    shelf = render(page, data, "#docs", "#main").split('id="g-how-to"')[1].split("</section>")[0]
    for text in ("Put the app on your iPhone for the first time</a>", "After this, My App runs on your own iPhone", "<small>Not tried yet</small>", "<small>Worked on 30 Dec"):
        assert text in shelf, (text, shelf)
    assert "How to</a>" in render(page, data, "#docs", "#nav")
    one = render(page, data, "#docs/how-to/first-iphone-build.md", "#main")
    assert "Press Run in Xcode" in one and "first iOS build" in one and "From now on" in one, one
    found = render(page.replace("\nroute();\n</script>", "\nroute(); $('#q').value = 'first ios build'; search();\n</script>"), data, "#docs", "#hits")
    assert "#docs/how-to/first-iphone-build.md" in found.split("</a>")[0], found


GUIDE = """
## How to test
### Before you start
- System Settings → Privacy: switch My App on. Once.
### Steps
1. Open Reports and click Export. → A progress window opens.
2. Cancel it. → Export is active again, and only you see it.
3. Export from your own account. → Excel opens it. Only you: the agents have no account.
### Put it back
- Delete the file.
"""


def goals_and_guides(page, data):
    """A feature shows its goal, its links and the test guide; a bug shows what should happen. Files without them look as before."""
    one = render(page, data, "#features/016-guide/spec.md", "#main")
    assert one.index("A shop owner sends a report.") < one.index("They copy numbers by hand.") and "Others can use: the export file" in one, one
    assert "How to test it</a>" in one, "the way to the guide is missing"
    checks = render(page, data, "#features/016-guide/spec.md?tab=checks", "#main")
    for text in ("How to test it</h2>", "Before you start", "switch My App on", "A progress window opens", "<strong>Only you:</strong> the agents", "Put it back"):
        assert text in checks, (text, checks)
    assert "Only you can try" not in checks, "the marked step is listed a second time"
    assert "progress window" not in render(page, data, "#features/016-guide/spec.md?tab=technical", "#main")
    old = render(page, data, "#features/007-try/spec.md?tab=checks", "#main")
    assert "Only you can try these" in old and "How to test it" not in old, old

    bug = lambda i: render(page, data, f"#bug/{i}", "#bugs>article")
    for i, goal, cause in (("B-001", "The button works after an error", "A flag stays set"), ("B-002", "The total is right", ""), ("B-003", "", "A rounding error")):
        html = bug(i)
        assert ("What should happen</h3>" in html) == bool(goal) and goal in html, html
        assert ("<dt>Cause</dt>" in html) == bool(cause) and cause in html, html
        assert "Goal:" not in html and "Cause:" not in html, html


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "demo"
        run(HOME / "new-project.py", root, "--name", "Demo", "--repo", "app:app-repo", "--repo", "api:api-repo")
        out, empty = page_data(root)  # an empty project builds too
        assert empty["features"] == [] and empty["map"] is None and empty["about"] == ""

        facts = (root / "CLAUDE.md").read_text(encoding="utf-8")
        facts = facts.replace("Demo: TODO one sentence: what it is and for whom", "Demo: saves pages, for people who read later.")
        facts = facts.replace("| `app` | `app-repo/` | TODO |", "| `app` | `app-repo/` | Mac app: the reading list, all windows |")
        facts = re.sub(r"\| TODO architecture.*", "| Words we use | `docs/words.md` | naming something | Product |\n| Outside | `../secret.md` | never | |", facts)
        (root / "CLAUDE.md").write_text(facts, encoding="utf-8")
        (root.parent / "secret.md").write_text("# Secret\n", encoding="utf-8")
        for name in ("requirements", "words", "environment", "contract"):
            (root / f"docs/{name}.md").write_text(f"# {name}\nFirst sentence.\n", encoding="utf-8")
        (root / "docs/contract.md").write_text(CONTRACT, encoding="utf-8")
        (root / "backlog.md").write_text(BACKLOG, encoding="utf-8")
        (root / "docs/connections.md").write_text(CONNECTIONS, encoding="utf-8")

        (root / "features/002-done/screens").mkdir(parents=True)
        for name in ("app-main-window.png", "notes.txt"):
            (root / "features/002-done/screens" / name).write_bytes(b"")
        # the example article agents copy from, once as it stands and once tried
        article = re.search(r"### How-to articles.*?````markdown\n(.*?)````", (HOME / "template/docs/orchestration.md").read_text(encoding="utf-8"), re.S)[1]
        (root / "docs/how-to").mkdir()
        (root / "docs/how-to/first-iphone-build.md").write_text(article, encoding="utf-8")
        (root / "docs/how-to/api-key.md").write_text("# Get an API key\n\nThe app can sync.\n\nAsked as: token\n\nWorked on 2026-12-30\n", encoding="utf-8")
        both, tasks = ("Repos: app, api", "Branch: feature/x"), "1. [app] One — app done a1b2c3d\n2. [api] Two — api done b1b2c3d\n"
        checks = lambda *lines: tasks + "\n## Checks\n" + "\n".join("- " + x for x in lines) + "\n"
        spec(root, "001-old", "001 Old", "superseded by [002](../002-done/spec.md)")
        spec(root, "002-done", "002 Done", "done")
        spec(root, "003-build", "003 Build", "in-progress", *both, tasks="1. [app] One — app done a1b2c3d\n2. [api] Two — api\n")
        spec(root, "004-review", "004 Review", "in-progress", *both, tasks=checks("app: code review passed a1b2c3d (round 1)", "api: code review sent back b1b2c3d (round 1)"))
        spec(root, "005-test", "005 Test", "in-progress", *both, tasks=checks(
            "app: code review sent back 1111111 (round 1): three details · code review passed a1b2c3d (round 2) · QA sent back a1b2c3d (round 1; B-001 open) · code review passed c1b2c3d (round 3)",
            "api: code review sent back 1111111 (round 1), passed b1b2c3d (round 2) · QA passed `b1b2c3d` (round 1)"))
        spec(root, "006-fix", "006 Fix", "in-progress", *both, tasks=checks("app: code review passed a1b2c3d (round 1) · QA sent back a1b2c3d (round 1)", "api: code review passed b1b2c3d (round 1)"))
        spec(root, "007-try", "007 Try", "in-progress", *both, tasks=checks(
            "app: code review passed a1b2c3d (round 1) · QA passed a1b2c3d (round 2)", "api: code review passed b1b2c3d (round 1) · QA skipped by the owner",
            "criteria: 1-3, 5 passed · 4 owner · 6 failed") + "\n## For the owner\n- Try it signed in. We have no account.\n- Try it twice.\n")
        spec(root, "008-stale", "008 Stale", "in-progress", *both, tasks=checks("app: code review passed a1b2c3d (round 1) · QA passed f1f2f3f (round 1)", "api: code review passed b1b2c3d · QA passed b1b2c3d"))
        spec(root, "009-ready", "009 Ready", "ready", *both)
        spec(root, "010-draft", "010 Draft", "draft", *both)
        spec(root, "011-asks", "011 Asks", "draft", *both)
        with (root / "features/011-asks/spec.md").open("a", encoding="utf-8") as f:
            f.write("## Open questions\n1. Which colour?\n   - a detail\n2. How many?\n\n## Out of scope\n- Nothing\n")
        spec(root, "012-parent", "012 Parent", "draft", "Kind: parent", "Branch: feature/012-parent")
        spec(root, "012-parent/013-a", "013 A", "done", "Repos: app")
        spec(root, "012-parent/014-b", "014 B", "ready", "Repos: app")
        spec(root, "015-odd", "015 Odd", "paused")
        passed = checks("app: code review passed a1b2c3d (round 1) · QA passed a1b2c3d (round 1)")
        spec(root, "016-guide", "016 Guide", "in-progress", "Repos: app", tasks=passed + GUIDE)
        (root / "features/016-guide/spec.md").write_text("# 016 Guide\nStatus: in-progress\nRepos: app\n\n## Goal\nA shop owner sends a report.\n\n## Why\nThey copy numbers by hand.\n\n"
                                                         "## Connects to\n- Uses: 002 Done, the table\n- Helps: 099 Nowhere\n- Others can use: the export file\n", encoding="utf-8")
        spec(root, "017-plain", "017 Plain", "in-progress", "Repos: app", tasks=passed + GUIDE.replace("Only you:", "Well,"))
        with (root / "bugs/bugs.md").open("a", encoding="utf-8") as f:
            f.write("| B-001 | bug | Export button stays off. Cancel an export. Goal: The button works after an error. Cause: A flag stays set | 2026-12-07 · usage | open | | |\n"
                    "| B-002 | bug | The total is wrong. Add two discounts. Goal: The total is right | 2026-12-08 · usage | open | | |\n"
                    "| B-003 | bug | A cent is missing. Add tax. Cause: A rounding error | 2026-12-09 · usage | fixed | | |\n")

        out, data = page_data(root)
        f = {x["id"]: x for x in data["features"]}
        at = lambda i: (f[i]["group"], f[i]["step"], f[i]["now"])
        expected = {"001": ("old", 0, "Replaced"), "002": ("done", 6, "Done"), "003": ("built", 2, "Build"),
                    "004": ("built", 3, "Code review, round 2, api"), "005": ("built", 4, "Test, round 2, app"), "006": ("built", 3, "Code review after a fix, app"),
                    "007": ("turn", 5, "Try it, then merge"), "008": ("built", 4, "Test, round 2, app"), "009": ("planned", 1, "Ready to build"),
                    "010": ("planned", 0, "Spec not finished"), "011": ("turn", 0, "Answer 2 questions"), "012": ("built", 2, "Build"), "015": ("planned", 0, "Paused")}
        for i, want in expected.items():
            assert at(i) == want, (i, at(i), want)
        assert f["003"]["part"] == 50 and f["012"]["note"] == "1 of 2 parts are ready"
        assert f["007"]["cmd"] == "Merge 007" and len(f["007"]["owner"]) == 2 and "2 steps" in f["007"]["note"]
        assert at("016") == ("turn", 5, "Try it, then merge") and len(f["016"]["owner"]) == 1 and "1 step only you can try" in f["016"]["note"], f["016"]
        assert at("017") == at("016") and f["017"]["owner"] == [] and f["017"]["note"] == "Built and checked", f["017"]
        assert f["007"]["criteria"] == {"1": "passed", "2": "passed", "3": "passed", "5": "passed", "4": "owner", "6": "failed"}, f["007"]["criteria"]
        assert f["007"]["checks"]["api"]["qa"][0] == "skipped"

        assert data["owns"] == {"app": "Mac app: the reading list, all windows", "api": ""}, data["owns"]
        assert f["002"]["screens"] == ["app-main-window.png"] and f["003"]["screens"] == []

        groups = {d["path"]: d["group"] for d in data["documents"]}
        assert groups == {"CLAUDE.md": "How we work", "docs/requirements.md": "Product", "docs/words.md": "Product", "docs/contract.md": "Technical",
                          "docs/how-to/api-key.md": "How to", "docs/how-to/first-iphone-build.md": "How to", "docs/environment.md": "Running it", "docs/orchestration.md": "How we work"}, groups
        assert "../secret.md" not in data["docs"], "a document outside the project got in"
        assert data["about"] == "saves pages, for people who read later."

        assert {b["id"]: b["repos"] for b in data["backlog"]}["BL-03"] == ["app", "api"], "only the first of several tags is read"
        assert not any("`[" in b["text"] for b in data["backlog"])

        m = data["map"]
        assert [p["name"] for p in m["places"]] == ["On your Mac", "AWS, Frankfurt"] and m["places"][1]["cloud"]
        assert next(p for p in m["parts"] if p["name"] == "Page files")["code"] == "api", "a folder under Code is not read as its repo"
        assert len(m["parts"]) == 7 and len(m["lines"]) == 5
        assert [s["lines"] for s in m["flows"][0]["steps"]] == [[0], [1, 2], [], []], m["flows"]
        assert m["flows"][0]["steps"][2]["text"] == "Done (nothing moves)"
        for why in ('"Oven" has the unknown kind', '"Oven" stands on "Kitchen"', '"Mac app" to "Nowhere"', 'follows "Library → Lists"'):
            assert why in out, (why, out)
        page = (root / "docs.html").read_text()
        assert not re.search(r"/\*(MARKED|MAP|DATA)\*/", page) and not re.search(r'(src|href)="https?://', page.split("<script>")[0]), "the page is not complete in itself"

        # the example agents copy from must work as it stands
        guide = (HOME / "template/docs/orchestration.md").read_text().split("## Map of the system")[1]
        (root / "docs/connections.md").write_text(re.search(r"```markdown\n(.*?)```", guide, re.S)[1])
        out = run(root / "scripts/docs-site.py")
        assert "warning" not in out, out

        if shutil.which("node"):
            layout(m)
            legend(m)
            feature_list(page, data)
            apps(page, data)
            how_to(page, data)
            ideas(page, data)
            goals_and_guides(page, data)
        else:
            print("Node is not installed: the map's layout, the features and the ideas were not checked")
    print("ok")


if __name__ == "__main__":
    main()
