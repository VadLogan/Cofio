#!/usr/bin/env python3
"""Build docs.html: one searchable page over features/, bugs/, docs/ and backlog.md.

Usage: python3 scripts/docs-site.py && open docs.html
       python3 scripts/docs-site.py --status    print every feature and idea by state, build nothing
Rerun after docs change. The page itself is scripts/docs-site.html; this file only
collects the data and inlines it with marked, so docs.html works offline.
"""
import argparse, json, re, subprocess
from collections import Counter
from datetime import date
from pathlib import Path
from textwrap import fill, shorten

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs.html"


def project_facts():
    """(product name, {repo tag: path}, {repo tag: main branch}) from "Project facts" in CLAUDE.md."""
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    product = re.search(r"^### Product\s+([^:\n]+)", text, re.M)
    section = re.search(r"^### Repos\n(.*?)(?=^##|\Z)", text, re.M | re.S)
    repos = re.findall(r"^\| `(\w+)` \| `([^`]+)`", section[1] if section else "", re.M)
    main = re.search(r"^Main branch: `([^`]+)`(.*)", text, re.M)
    own = dict(re.findall(r"in `(\w+)`: `([^`]+)`", main[2] if main else ""))
    return (product[1].strip() if product else ROOT.name), dict(repos), {r: own.get(r, main[1] if main else "main") for r, _ in repos}


NAME, REPOS, MAIN = project_facts()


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
    """path -> date of its last commit, or its modification date while it has uncommitted changes."""
    dates, day = {}, ""
    for line in git("-c", "core.quotePath=off", "log", "--format=%x00%as", "--name-only").splitlines():
        if line.startswith("\0"):
            day = line[1:]
        elif line:
            dates.setdefault(line, day)
    for line in git("-c", "core.quotePath=off", "status", "--porcelain", "-uall").splitlines():
        path = line[3:].strip('"')
        if (ROOT / path).is_file():
            dates[path] = date.fromtimestamp((ROOT / path).stat().st_mtime).isoformat()
    return dates


def field(text, name):
    m = re.search(rf"^{name}:[ \t]*(.+)$", text, re.M)
    return m[1].strip() if m else ""


def read_features(docs, merged):
    features = []
    for path, d in docs.items():
        if not re.match(r"features/.+/spec\.md$", path):
            continue
        folder, text = path.removesuffix("/spec.md"), d["text"]
        num, _, title = d["title"].partition(" ")
        status, branch = field(text, "Status"), field(text, "Branch")
        tasks = docs.get(folder + "/tasks.md", {}).get("text", "")
        branches = re.findall(r"feature/[\w.-]+", branch)[:1]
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
            tags = re.search(r"\s*`((?:\[\w+\])+)`", m[3])
            text = m[3].replace(tags[0], "", 1) if tags else m[3]
            started = re.search(r"\s*→ (features/\S+?)/?$", text)
            text = text[:started.start()] if started else text
            text, _, source = text.rpartition(" — ") if " — " in text else (text, "", "")
            items.append({"id": m[2], "text": text, "source": source, "section": section,
                          "status": "picked up" if m[1] == "x" else "idea",
                          "repos": re.findall(r"\w+", tags[1]) if tags else [],
                          "feature": started[1] + "/spec.md" if started else ""})
    return items


def collect():
    """(docs, features, bugs, backlog): everything the page and the status list are made from."""
    dates, merged, docs = last_changes(), merged_branches(), {}
    for p in [ROOT / "backlog.md", *sorted((ROOT / "docs").glob("*.md")),
              *sorted((ROOT / "bugs").rglob("*.md")), *sorted((ROOT / "features").rglob("*.md"))]:
        path, text = p.relative_to(ROOT).as_posix(), p.read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M)
        docs[path] = {"title": title[1].strip() if title else p.stem, "text": text, "updated": dates.get(path, "")}

    features = read_features(docs, merged)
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
        "name": NAME, "repos": list(REPOS),
        "docs": docs, "features": features, "bugs": bugs, "backlog": backlog,
        "attachments": {d.relative_to(ROOT).as_posix(): sorted(f.name for f in d.iterdir() if f.is_file() and f.name != ".DS_Store")
                        for d in sorted((ROOT / "bugs").iterdir()) if d.is_dir()},
        "built": date.today().isoformat(),
    }
    page = (ROOT / "scripts/docs-site.html").read_text(encoding="utf-8")
    page = page.replace("/*MARKED*/", (ROOT / "scripts/vendor/marked.min.js").read_text(encoding="utf-8"))
    # data goes in last, with "<" escaped, so nothing written in a doc can end the script or be replaced
    page = page.replace("/*DATA*/null", json.dumps(data).replace("<", "\\u003c"))
    OUT.write_text(page, encoding="utf-8")
    print(f"{OUT.name}: {len(docs)} docs, {len(features)} features, {len(bugs)} bugs, {len(backlog)} backlog items")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--status", action="store_true", help="print every feature and idea by state, build nothing")
    print(status()) if cli.parse_args().status else build()
