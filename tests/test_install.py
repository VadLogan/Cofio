"""The installer: a fresh install, the move from the old name, and skills that belong to someone else."""
import os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = "<!-- installed by app-workflow, edit it there -->"


def install(home):
    return subprocess.run([sys.executable, str(ROOT / "install.py")], env={**os.environ, "HOME": str(home)}, capture_output=True, text=True)


def skill(home, name, text):
    f = Path(home) / ".claude/skills" / name / "SKILL.md"
    f.parent.mkdir(parents=True)
    f.write_text(text, encoding="utf-8")
    return f


with tempfile.TemporaryDirectory() as home:
    r = install(home)
    assert r.returncode == 0, r.stderr
    assert sorted(p.name for p in (Path(home) / ".claude/skills").iterdir()) == ["cofio", "improve-agents", "new-project"]
    assert install(home).returncode == 0, "a second run updates its own skills"

with tempfile.TemporaryDirectory() as home:  # installed before 1.9.0, as app-workflow
    old, project = skill(home, "app-workflow", f"old\n\n{OLD}\n"), skill(home, "new-project", f"old\n\n{OLD}\n")
    r = install(home)
    assert r.returncode == 0, r.stderr
    assert not old.parent.exists(), "the old command is gone"
    assert OLD not in project.read_text(encoding="utf-8")
    assert "/app-workflow is now /cofio" in r.stdout

with tempfile.TemporaryDirectory() as home:  # the user's own files are never touched
    own = skill(home, "app-workflow", "my own skill")
    assert install(home).returncode == 0
    assert own.read_text(encoding="utf-8") == "my own skill"

with tempfile.TemporaryDirectory() as home:  # an extra file next to the old command stays
    old = skill(home, "app-workflow", f"old\n\n{OLD}\n")
    (old.parent / "notes.md").write_text("mine")
    assert install(home).returncode == 0
    assert not old.exists() and (old.parent / "notes.md").exists()

with tempfile.TemporaryDirectory() as home:
    skill(home, "cofio", "someone else's skill")
    r = install(home)
    assert r.returncode != 0 and "other skills with these names" in r.stderr

print("ok")
