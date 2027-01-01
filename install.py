#!/usr/bin/env python3
"""Install the framework for the current user, or update it after a git pull.

Puts /new-project, /improve-agents and /cofio into ~/.claude/skills and the knowledge packs into
~/.claude/agent-knowledge. Packs that are already there are kept: they hold what your agents learned.
"""
import shutil, sys
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("Python 3.9 or newer is needed")
HERE = Path(__file__).resolve().parent
CLAUDE = Path.home() / ".claude"
MARK = "<!-- installed by cofio, edit it there -->"
OLD_MARK = "<!-- installed by app-workflow, edit it there -->"  # the name before 1.9.0

skills = {CLAUDE / "skills" / f.parent.name / "SKILL.md": f for f in sorted((HERE / "skills").glob("*/SKILL.md"))}
foreign = [str(p) for p in skills if p.exists() and not any(m in p.read_text(encoding="utf-8") for m in (MARK, OLD_MARK))]
if foreign and "--force" not in sys.argv[1:]:
    sys.exit("You have other skills with these names. Move them away, or run with --force to replace them:\n" + "\n".join(foreign))
if not shutil.which("git"):
    sys.exit("git is needed")

for target, source in skills.items():
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source.read_text(encoding="utf-8").replace("{{SOURCE}}", str(HERE)).rstrip() + f"\n\n{MARK}\n", encoding="utf-8")

old = CLAUDE / "skills/app-workflow/SKILL.md"
renamed = old.exists() and OLD_MARK in old.read_text(encoding="utf-8")
if renamed:
    old.unlink()
    if not any(old.parent.iterdir()):
        old.parent.rmdir()

packs, new = CLAUDE / "agent-knowledge", []
for source in sorted((HERE / "knowledge").rglob("*.md")):
    name = source.relative_to(HERE / "knowledge")
    if not (packs / name).exists():
        (packs / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, packs / name)
        new.append(str(name))
index = (packs / "README.md").read_text(encoding="utf-8")
unlisted = [n for n in new if n not in ("README.md", "inbox.md") and f"`{n}`" not in index]

print("commands:", ", ".join("/" + p.parent.name for p in skills))
if renamed:
    print("/app-workflow is now /cofio")
print("knowledge packs added:", ", ".join(new) or "none, yours are kept")
if unlisted:
    print("add these to the index in", packs / "README.md", "or agents won't read them:", ", ".join(unlisted))
print("\nNow open a new Claude Code session and type:\n  /new-project             a project from scratch\n  /new-project ~/my-app    a project that already has code")
