#!/usr/bin/env python3
"""Build docs.html: one searchable page over features/, bugs/, docs/ and backlog.md.

Usage: python3 scripts/docs-site.py && open docs.html
       python3 scripts/docs-site.py --status    print every feature and idea by state, build nothing
Rerun after docs change. The page itself is scripts/docs-site.html and its map scripts/docs-map.js;
this file only collects the data and inlines everything, so docs.html works offline.
"""
import argparse, json, re, subprocess
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from textwrap import fill, shorten

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs.html"


def project_facts():
    """(product name, what it is, {repo tag: path}, {repo tag: what it owns}, {repo tag: main branch}, its documents) from "Project facts" in CLAUDE.md."""
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    product = re.search(r"^### Product\s+([^:\n]+):?[ \t]*(.*)", text, re.M)
    section = re.search(r"^### Repos\n(.*?)(?=^##|\Z)", text, re.M | re.S)
    table = re.findall(r"^\| `(\w+)` \| `([^`]+)`[^|\n]*(?:\|([^|\n]*))?", section[1] if section else "", re.M)
    repos, owns = [(tag, path) for tag, path, _ in table], {tag: "" if "TODO" in what else what.strip() for tag, _, what in table}
    main = re.search(r"^Main branch: `([^`]+)`(.*)", text, re.M)
    own = dict(re.findall(r"in `(\w+)`: `([^`]+)`", main[2] if main else ""))
    listed = re.search(r"^### Documents\n(.*?)(?=^##|\Z)", text, re.M | re.S)
    documents = {}  # path -> its row: name, when to read it, group
    for row in re.findall(r"^\|(.+)\|\s*$", listed[1] if listed else "", re.M):
        cells = [c.strip() for c in row.split("|")] + [""] * 2
        if m := re.fullmatch(r"`([^`]+)`", cells[1]):
            documents[m[1]] = {"name": cells[0], "when": cells[2], "group": cells[3]}
    about = product[2].strip() if product and "TODO" not in product[2] else ""
    return (product[1].strip() if product else ROOT.name), about, dict(repos), owns, {r: own.get(r, main[1] if main else "main") for r, _ in repos}, documents


NAME, ABOUT, REPOS, OWNS, MAIN, DOCUMENTS = project_facts()


def git(*args, cwd=ROOT):
    """git output, or "" when the repo isn't there (the page then just lacks that data)."""
    try:
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def merged_branches():
    """branch -> [{repo, pr, date, url}] from the merge commits on each repo's main branch at origin."""
    out = {}
    for repo, folder in REPOS.items():
        url = re.sub(r"\.git$", "", git("remote", "get-url", "origin", cwd=ROOT / folder).strip())
        url = re.sub(r"^(?:ssh://)?git@([^:/]+)[:/]", r"https://\1/", url)
        for merge in git("log", f"origin/{MAIN[repo]}", "--merges", "--format=%as %s %b%x00", cwd=ROOT / folder).split("\0"):
            if m := re.match(r"\s*(\S+) Merge pull request #(\d+) from [^/]+/(\S+)", merge):  # GitHub
                day, number, branch, page = *m.groups(), "pull"
            elif m := re.match(r"\s*(\S+) Merge branch '([^']+)' into .*?See merge request \S*!(\d+)", merge, re.S):  # GitLab
                day, branch, number, page = *m.groups(), "-/merge_requests"
            else:
                continue
            out.setdefault(branch, []).append({"repo": repo, "pr": int(number), "date": day, "url": f"{url}/{page}/{number}"})
    return out


def last_changes():
    """(path -> date of its last commit, or its modification date while it has uncommitted changes; path -> date of its first commit)."""
    dates, first, day = {}, {}, ""
    for line in git("-c", "core.quotePath=off", "log", "--format=%x00%as", "--name-only").splitlines():
        if line.startswith("\0"):
            day = line[1:]
        elif line:
            dates.setdefault(line, day)
            first[line] = day
    for line in git("-c", "core.quotePath=off", "status", "--porcelain", "-uall").splitlines():
        path = line[3:].strip('"')
        if (ROOT / path).is_file():
            dates[path] = date.fromtimestamp((ROOT / path).stat().st_mtime).isoformat()
    return dates, first


def field(text, name):
    m = re.search(rf"^{name}:[ \t]*(.+)$", text, re.M)
    return m[1].strip() if m else ""


def section(text, title):
    m = re.search(rf"^## {title}\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S | re.I)
    return m[1] if m else ""


def items(text):
    """The list items of a section, without the lines below each one."""
    found = re.findall(r"^(?:[-*]|\d+[.)])[ \t]+(.+)$", text, re.M)
    return [i for i in found if not re.match(r"(none|nothing)\b.{0,3}$", i, re.I)]


def read_checks(tasks):
    """({repo: {"review" | "qa": [result, commit, round]}}, {criterion number: result}) from "## Checks" in tasks.md.
    A line can hold the whole history of a repo: the last result of each check counts."""
    repos, criteria = {}, {}
    for who, line in re.findall(r"^- (\w+): (.+)$", section(tasks, "Checks"), re.M):
        if who == "criteria":
            for part in re.split(r"[·;]", line):
                if m := re.match(r"\s*([\d,\s–-]+)\s+(passed|failed|owner|not tested)", part):
                    for a, b in re.findall(r"(\d+)(?:\s*[–-]\s*(\d+))?", m[1]):
                        criteria.update({n: m[2] for n in range(int(a), min(int(b or a), 999) + 1)})
        elif who in REPOS:
            found, kind = repos.setdefault(who, {}), ""
            line = re.sub(r"\((round \d+)[^)]*\)", r"\1", line)
            for name, result, commit, turn in re.findall(r"(?:(code review|QA)\s+)?\b(passed|sent back|skipped)\b(?:\s+`?([0-9a-f]{7,})`?)?(?:[^·]*?\bround (\d+))?", line):
                kind = {"code review": "review", "QA": "qa"}.get(name, kind)
                if kind:
                    found.pop(kind, None)  # so the order is the order of the last results
                    found[kind] = [result, commit, int(turn or 1)]
    return repos, criteria


def check_stage(f):
    """(step, what is happening, a note, whether every check is through) for a feature whose tasks are done. 3 is code review, 4 the test."""
    worst = (5, "", "", True)
    for repo in f["repos"] or ["?"]:
        found = f["checks"].get(repo, {})
        review, qa = found.get("review"), found.get("qa")
        ok = lambda c: c and c[0] != "sent back"
        at = f", {repo}" if len(f["repos"]) > 1 else ""
        if not review or not ok(review):
            stage = (3, f"Code review, round {review[2] + 1 if review else 1}{at}", f"Round {review[2]} sent it back" if review else "The tasks are done")
        elif qa and not ok(qa) and list(found)[-1] == "qa":
            stage = (3, f"Code review after a fix{at}", f"The test sent it back in round {qa[2]}")
        elif not ok(qa) or (review[1] and qa[1] and review[1][:7] != qa[1][:7]):
            stage = (4, f"Test, round {qa[2] + 1 if qa else 1}{at}", "Code review passed")
        else:
            continue
        worst = min(worst, (*stage, False), key=lambda s: s[0])
    return worst


def progress(f, parts):
    """Where a feature stands for the owner: group (turn, built, planned, done, old), step 0-6 (spec, plan, build, review, test, merge),
    part (percent of that step), now and note (words), cmd (what to tell Claude)."""
    num, state, family = f["id"], f["state"], [p for p in parts if p["state"] != "replaced"]
    say = lambda group, step, now, note, cmd="", part=50: {"group": group, "step": step, "now": now, "note": note, "cmd": cmd, "part": part}
    if state == "replaced":
        return say("old", 0, "Replaced", "")
    if state == "done":
        return say("done", 6, "Done", "")
    if state == "merged":
        return say("turn", 5, "Try it, then close", "Merged, not closed yet", f"/feature {num}")
    if f["questions"] and state == "draft":
        return say("turn", 0, f"Answer {f['questions']} question{'s' * (f['questions'] > 1)}", "The spec can't go on without them", f"/feature {num}")
    if family and (state == "in-progress" or any(p["state"] in ("in-progress", "merged", "done") for p in family)):
        ready = sum(p["state"] in ("done", "merged") or p["landed"] for p in family)
        if ready == len(family):
            return say("turn", 5, "Try it, then merge", "All parts are ready", f"Merge {num}")
        return say("built", 2, "Build", f"{ready} of {len(family)} parts are ready", part=round(100 * ready / len(family)))
    if state == "draft":
        return say("planned", 0, "Spec not finished", "Go on when you want", f"/feature {num}")
    if state == "ready":
        cmd = f"/feature {num}" if f["isParent"] else f"/feature dispatch {num}" if f["tasks"] else f"/feature plan {num}, then dispatch it"
        return say("planned", 2 if f["tasks"] else 1, "Ready to build", "Start it when you want", cmd)
    if state != "in-progress":
        return say("planned", 0, state.capitalize(), "", f"/feature {num}")
    if f["landed"]:
        return say("built", 5, "Ready", "It waits for the other parts")
    if f["merged"]:
        missing = [r for r in f["repos"] if r not in {m["repo"] for m in f["merged"]}]
        return say("turn", 5, "Merge the rest", f"Not merged yet: {', '.join(missing) or 'unknown'}", f"/feature status {num}")
    if (f["tasksDone"] or not f["checks"]) and (not f["tasks"] or f["tasksDone"] < f["tasks"]):
        note = f"{f['tasksDone']} of {f['tasks']} tasks are done" if f["tasks"] else "No task list yet"
        return say("built", 2, "Build", note, part=round(100 * f["tasksDone"] / f["tasks"]) if f["tasks"] else 0)
    step, now, note, through = check_stage(f)
    if not through:
        return say("built", step, now, note)
    if f["parent"]:
        return say("built", 5, "Checked", "It goes to its parent's branch next")
    left = len(f["owner"])
    return say("turn", 5, "Try it, then merge", f"Built and checked. {left} step{'s' * (left > 1)} only you can try" if left else "Built and checked", f"Merge {num}")


def read_features(docs, merged, first):
    features = []
    for path, d in docs.items():
        if not re.match(r"features/.+/spec\.md$", path):
            continue
        folder, text = path.removesuffix("/spec.md"), d["text"]
        num, _, title = d["title"].partition(" ")
        status, branch = field(text, "Status"), field(text, "Branch")
        tasks = docs.get(folder + "/tasks.md", {}).get("text", "")
        guide = section(tasks, "How to test")
        tasks = tasks.replace(guide, "") if guide else tasks  # its numbered steps are not tasks
        branches = re.findall(r"feature/[\w.-]+", branch)[:1]
        checks, criteria = read_checks(tasks)
        features.append({
            "id": num, "title": title, "path": path, "folder": folder,
            "status": re.match(r"[\w-]*", status)[0] or "draft",
            "replacedBy": (re.search(r"superseded by \[(\d+)", status) or [None, ""])[1],
            "landed": "(landed)" in branch,
            "isParent": field(text, "Kind") == "parent",
            "parent": folder.split("/")[1] if folder.count("/") == 2 else "",
            "repos": [r for r in REPOS if r in re.split(r"\W+", field(text, "Repos") or branch)],
            "branch": branches[0] if branches else "",
            "merged": merged.get(branches[0], []) if branches else [],
            "tasks": len(re.findall(r"^\d+\w?\. ", tasks, re.M)),
            "tasksDone": len(re.findall(r"^\d+\w?\. .*\bdone `?[0-9a-f]{7,}", tasks, re.M)),
            "updated": max(x["updated"] for p, x in docs.items() if p.startswith(folder + "/")),
            "created": first.get(path, ""), "asBuilt": field(text, "Kind") == "as-built",
            "questions": len(items(section(text, "Open questions"))),
            "screens": sorted(p.name for p in (ROOT / folder / "screens").glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp")),
            "checks": checks, "criteria": criteria, "owner": [i for i in items(guide) if re.search(r"\bOnly you:", i)] if guide else items(section(tasks, "For the owner")),
        })
    # folders sort parents right before their sub-features
    features.sort(key=lambda f: f["folder"])
    parents = {f["folder"].split("/")[1]: f for f in features if f["isParent"]}
    for f in features:
        parent = parents.get(f["parent"])
        f["parent"] = parent["id"] if parent else ""
        # a replaced parent takes its parts with it, whatever their own spec still says
        if f["replacedBy"] or (parent and parent["replacedBy"]):
            f["replacedBy"], f["status"] = f["replacedBy"] or parent["replacedBy"], "replaced"
        # "merged" is not a status anyone writes: the doc still says in progress, but every repo's PR is on main
        shipped = f["repos"] and {m["repo"] for m in f["merged"]} >= set(f["repos"])
        f["state"] = "merged" if f["status"] == "in-progress" and shipped else f["status"]
    for f in features:
        f.update(progress(f, [p for p in features if p["parent"] == f["id"]]))
    return features


def read_bugs(docs, features, merged):
    owner = {f["folder"]: f["id"] for f in features}
    bugs = []
    for path, d in docs.items():
        if not path.endswith("bugs.md"):
            continue
        for line in d["text"].splitlines():
            if not re.match(r"\|\s*B-\d+", line):
                continue
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if len(cells) != 7:
                print(f"warning: {path}: {cells[0]} has {len(cells)} columns, expected 7")
                cells = (cells + [""] * 7)[:7]
            num, kind, text, found, status, fix, test = cells
            branch = re.search(r"fix/B-[\w.-]+", fix)
            when, _, how = found.partition(" · ")
            bugs.append({"id": num, "kind": kind, "text": text, "found": when, "how": how, "status": status,
                         "fix": fix, "test": test, "doc": path, "feature": owner.get(path.removesuffix("/bugs.md"), ""),
                         "merged": merged.get(branch[0], []) if branch else []})
    return sorted(bugs, key=lambda b: b["id"], reverse=True)


def read_backlog(docs):
    items, section = [], ""
    for line in docs["backlog.md"]["text"].splitlines():
        if line.startswith("## "):
            section = re.sub(r"\s*\(.*\)", "", line[3:])
        m = re.match(r"- \[([ x])\] (BL-\d+) (.+)", line)
        if m:
            tags = re.search(r"(?:\s*`(?:\[\w+\])+`)+", m[3])  # `[app]` `[api]` or `[app][api]`
            text = m[3].replace(tags[0], "", 1) if tags else m[3]
            started = re.search(r"\s*→ (features/\S+?)/?$", text)
            text = text[:started.start()] if started else text
            text, _, source = text.rpartition(" — ") if " — " in text else (text, "", "")
            items.append({"id": m[2], "text": text, "source": source, "section": section,
                          "status": "picked up" if m[1] == "x" else "idea",
                          "repos": re.findall(r"\w+", tags[0]) if tags else [],
                          "feature": started[1] + "/spec.md" if started else ""})
    return items


GROUPS = ["Product", "Technical", "How to", "Running it", "How we work"]


def doc_group(path):
    """The shelf a document stands on: its own in Project facts, else what its name says."""
    own = DOCUMENTS.get(path, {}).get("group", "")
    if own:
        return next((g for g in GROUPS if g.lower() == own.lower()), own)
    if path.startswith("docs/how-to/"):
        return "How to"
    name = path.rsplit("/", 1)[-1].lower()
    for group, known in {"How we work": r"orchestration|claude|contributing|workflow|process", "Running it": r"environment|setup|release|deploy|install|runbook",
                         "Product": r"requirement|product|design|roadmap|plan|legal|privacy|vision"}.items():
        if re.search(known, name):
            return group
    return "Technical"


def rows(text):
    """The rows of the first table in a text, without its heading."""
    lines = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", m)] for m in re.findall(r"^\|(.+)\|[ \t]*$", text, re.M)]
    return [r for r in lines[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]


KINDS = {"website", "extension", "desktop app", "phone app", "command line", "chat bot", "entry point", "service", "function", "timer", "ai model",
         "database", "cache", "search", "files", "queue", "sign-in", "payments", "messages", "other"}


def read_connections(docs):
    """docs/connections.md as {places, parts, lines, flows} for the map, or None. What doesn't fit is left out with a warning."""
    text = docs.get("docs/connections.md", {}).get("text", "")
    warn = lambda why: print(f"warning: docs/connections.md: {why}")
    get = lambda row, n: (row + [""] * n)[:n]
    tags = {path.rstrip("/"): tag for tag, path in REPOS.items()}  # Code is a repo's tag or its folder
    places = [{"name": n, "cloud": where.lower() == "cloud"} for n, where in (get(r, 2) for r in rows(section(text, "Places")))]
    parts, known = [], {p["name"] for p in places}
    for name, kind, product, place, code, what in (get(r, 6) for r in rows(section(text, "Parts"))):
        if name in {p["name"] for p in parts}:
            warn(f'"{name}" is listed twice')
            continue
        if kind.lower() not in KINDS:
            warn(f'"{name}" has the unknown kind "{kind}"')
        if place and place not in known:
            warn(f'"{name}" stands on "{place}", which is not under Places')
            place = ""
        parts.append({"name": name, "kind": kind.lower(), "product": product, "place": place, "code": tags.get(code.strip("`").rstrip("/"), code.strip("`")), "what": what})
    names, lines, flows = {p["name"] for p in parts}, [], []
    for a, b, say, how in (get(r, 4) for r in rows(section(text, "Connections"))):
        if a in names and b in names and a != b:
            lines.append({"from": a, "to": b, "say": say, "how": how})
        else:
            warn(f'the connection "{a}" to "{b}" needs two different parts')
    pairs = {frozenset((x["from"], x["to"])): i for i, x in reversed(list(enumerate(lines)))}
    for title, body in re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", section(text, "What happens"), re.M | re.S):
        steps = []
        for step in items(body):
            m = re.search(r"\s*\(([^()]*(?:→|->)[^()]*)\)\s*$", step)
            ids = []
            for pair in re.split(r"[;,]\s*", m[1]) if m else []:
                i = pairs.get(frozenset(x.strip() for x in re.split(r"→|->", pair)))
                ids.append(i) if i is not None else warn(f'"{title.strip()}" follows "{pair}", which is not under Connections')
            steps.append({"text": step[:m.start()] if m else step, "lines": ids})
        flows.append({"title": title.strip(), "steps": steps})
    used = {p["place"] for p in parts}
    return {"places": [p for p in places if p["name"] in used], "parts": parts, "lines": lines, "flows": flows} if parts else None


def collect():
    """(docs, features, bugs, backlog): everything the page and the status list are made from."""
    (dates, first), merged, docs = last_changes(), merged_branches(), {}
    listed = [ROOT / p for p in ["CLAUDE.md", *DOCUMENTS] if p.endswith(".md") and (ROOT / p).is_file() and (ROOT / p).resolve().is_relative_to(ROOT)]
    for p in [ROOT / "backlog.md", *dict.fromkeys([*listed, *sorted((ROOT / "docs").glob("*.md")), *sorted((ROOT / "docs/how-to").glob("*.md"))]),
              *sorted((ROOT / "bugs").rglob("*.md")), *sorted((ROOT / "features").rglob("*.md"))]:
        path, text = p.relative_to(ROOT).as_posix(), p.read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M)
        docs[path] = {"title": title[1].strip() if title else p.stem, "text": text, "updated": dates.get(path, "")}

    features = read_features(docs, merged, first)
    return docs, features, read_bugs(docs, features, merged), read_backlog(docs)


LABELS = {"in-progress": "In progress", "merged": "Merged, not closed", "ready": "Ready to build", "draft": "Planned"}
CLOSED = ["done", "replaced"]


def status():
    """Every feature, and every backlog idea that isn't one yet, as text grouped by state."""
    docs, features, bugs, backlog = collect()
    ideas = [b for b in backlog if b["status"] == "idea" and b["feature"] not in docs and not re.match(r"won.?t do", b["section"], re.I)]
    if not features and not ideas:
        return "Nothing is planned yet. Start with /feature new, or add an idea to backlog.md."

    def row(f):
        parts = [p["state"] for p in features if p["parent"] == f["id"]]
        notes = ["draft spec" if f["state"] == "draft" else "", f"part of {f['parent']}" if f["parent"] else "",
                 f"{parts.count('done')} of {len(parts)} parts done" if parts else "",
                 f"{f['tasksDone']} of {f['tasks']} tasks" if f["tasks"] else ""]
        return f["id"], shorten(f["title"], 60, placeholder="…"), ", ".join(f["repos"]), ", ".join(filter(None, notes))

    # a status nobody planned for keeps its own group, so no feature can disappear
    others = sorted({f["state"] for f in features} - {*LABELS, *CLOSED})
    rows = {s: [row(f) for f in features if f["state"] == s] for s in [*LABELS, *others]}
    rows["draft"] += [(b["id"], shorten(b["text"], 60, placeholder="…"), ", ".join(b["repos"]), b["section"]) for b in ideas]
    closed = {s: [f for f in features if f["state"] == s] for s in CLOSED}
    label = lambda s: LABELS.get(s, s.capitalize())

    counts = {"done": len(closed["done"]), **{s: len(r) for s, r in rows.items()}}
    total = sum(counts.values())
    out = [f"{total} feature{'' if total == 1 else 's'}: " + " · ".join(f"{n} {label(s).lower()}" for s, n in counts.items() if n)]
    widths = [max((len(r[c]) for group in rows.values() for r in group), default=0) for c in range(3)]
    for s, group in rows.items():
        if group:
            out += ["", label(s), *("  " + "  ".join([*(c.ljust(w) for c, w in zip(r, widths)), r[3]]).rstrip() for r in group)]
    for s, group in closed.items():
        if group:
            names = " · ".join(f"{f['id']} {f['title']}" + (f" (by {f['replacedBy']})" if f["replacedBy"] else "") for f in group)
            out += ["", label(s), fill(names, 110, initial_indent="  ", subsequent_indent="  ")]
    still_open = Counter(b["feature"] or "inbox" for b in bugs if b["status"] == "open")
    if still_open:
        out += ["", f"Open bugs: {sum(still_open.values())} (" + ", ".join(f"{k}: {n}" for k, n in sorted(still_open.items())) + ")"]
    return "\n".join(out)


def build():
    docs, features, bugs, backlog = collect()
    data = {
        "name": NAME, "about": ABOUT, "repos": list(REPOS), "owns": OWNS, "map": read_connections(docs), "groups": GROUPS,
        "documents": [{"path": p, "group": doc_group(p), "name": DOCUMENTS.get(p, {}).get("name", ""), "when": DOCUMENTS.get(p, {}).get("when", "")}
                      for p in docs if not re.match(r"(features|bugs)/|backlog\.md$|docs/connections\.md$", p)],
        "docs": docs, "features": features, "bugs": bugs, "backlog": backlog,
        "attachments": {d.relative_to(ROOT).as_posix(): sorted(f.name for f in d.iterdir() if f.is_file() and f.name != ".DS_Store")
                        for d in sorted((ROOT / "bugs").glob("*")) if d.is_dir()},
        "built": datetime.now().isoformat(timespec="minutes"),
    }
    page = (ROOT / "scripts/docs-site.html").read_text(encoding="utf-8")
    page = page.replace("/*MARKED*/", (ROOT / "scripts/vendor/marked.min.js").read_text(encoding="utf-8"))
    page = page.replace("/*MAP*/", (ROOT / "scripts/docs-map.js").read_text(encoding="utf-8"))
    # data goes in last, with "<" escaped, so nothing written in a doc can end the script or be replaced
    page = page.replace("/*DATA*/null", json.dumps(data).replace("<", "\\u003c"))
    OUT.write_text(page, encoding="utf-8")
    print(f"{OUT.name}: {len(docs)} docs, {len(features)} features, {len(bugs)} bugs, {len(backlog)} backlog items")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--status", action="store_true", help="print every feature and idea by state, build nothing")
    print(status()) if cli.parse_args().status else build()
