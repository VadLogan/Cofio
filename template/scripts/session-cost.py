#!/usr/bin/env python3
"""Cost of this project's Claude Code sessions per branch, from the local transcripts.

Usage: python3 scripts/session-cost.py [part of a branch name]     e.g. feature/047

Counts main sessions, not their subagents. Prices are API list prices for Opus 5.5/5.6 with a
1-hour cache (December 2026). On a subscription read them as a way to compare, not as a bill.
"""
import json, re, sys
from pathlib import Path

READ, WRITE, OUT = .20, 8, 20  # $ per million tokens
root = Path(__file__).resolve().parent.parent
folders = Path.home().joinpath(".claude/projects").glob(re.sub(r"[^A-Za-z0-9]", "-", str(root)) + "*")
want = sys.argv[1] if len(sys.argv) > 1 else ""
seen, rows = set(), {}
for path in sorted(f for d in folders for f in d.glob("*.jsonl")):
    requests, branch = {}, ""
    for line in path.open(errors="replace"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        name = entry.get("gitBranch") or ""
        if re.match(r"(feature|fix)/", name):
            branch = name  # the last one: a session can start on another branch
        message = entry.get("message") or {}
        if entry.get("type") == "assistant" and not entry.get("isSidechain") and message.get("usage"):
            requests[message["id"]] = message["usage"]  # repeated per content block, the last is complete
    new = [u for i, u in requests.items() if i not in seen]  # resumed sessions repeat old requests
    seen |= requests.keys()
    if not new or not branch or want not in branch:
        continue
    read, write, out = (sum(u.get(k) or 0 for u in new) for k in
                        ("cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))
    longest = max(sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) for u in new)
    row = rows.setdefault(branch, [0, 0, 0, 0])
    row[0] += 1
    row[1] += len(new)
    row[2] = max(row[2], longest)
    row[3] += (read * READ + write * WRITE + out * OUT) / 1e6

print(f"{'branch':48}{'sessions':>9}{'requests':>10}{'longest':>10}{'cost':>9}")
for branch, (n, req, longest, cost) in sorted(rows.items(), key=lambda r: -r[1][3]):
    print(f"{branch[:47]:48}{n:9}{req:10}{longest // 1000:9}k{cost:8.2f}$")
print(f"{'total':48}{sum(r[0] for r in rows.values()):9}{sum(r[1] for r in rows.values()):10}{'':10}{sum(r[3] for r in rows.values()):8.2f}$")
