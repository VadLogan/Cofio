#!/usr/bin/env python3
"""A virtual Mac where agents test Mac apps, so nothing opens on the owner's screen.

  virtual-mac.py status            the owner's answer, what is set up and the space it needs; changes nothing
  virtual-mac.py answer virtual    the owner agreed to the virtual Mac
  virtual-mac.py answer screen     the owner wants the tests on their own screen
  virtual-mac.py setup             download it, only after that yes and with enough space

When to ask and what to say: "Where agents test" in docs/orchestration.md.
There is one per computer, for every project. Everything it makes is in ~/.local/share/virtual-mac and ~/.tart.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

SETTINGS = Path.home() / ".claude/cofio.json"
IMAGES = {27: "ghcr.io/cirruslabs/macos-golden-gate-base:latest", 26: "ghcr.io/cirruslabs/macos-tahoe-base:latest"}
NEED, LEAVE = 45, 10  # GB: what the virtual Mac takes with a test running, and what has to stay free for the owner's Mac


class Stop(Exception):
    """A step that failed, in words for the agent."""


# The owner's answer

def settings():
    if not SETTINGS.exists():
        return {}
    try:
        return dict(json.loads(SETTINGS.read_text(encoding="utf-8")))
    except (ValueError, TypeError) as e:
        raise Stop(f"{SETTINGS} can't be read, correct it first: {e}")


def read_answer():
    return settings().get("tests")


def save_answer(answer):
    new = {**settings(), "tests": answer}
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(new, indent=1) + "\n", encoding="utf-8")


def need_yes():
    answer = read_answer()
    if answer == "screen":
        raise Stop("The owner chose their own screen for the tests")
    if answer != "virtual":
        raise Stop('There is no answer yet: ask the owner first, as "Where agents test" in docs/orchestration.md says')


# The computer

def output(*command):
    try:
        return subprocess.run(command, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:  # not a Mac
        return ""


def image():
    release = output("sw_vers", "-productVersion").split(".")[0]
    if output("sysctl", "-n", "hw.optional.arm64") != "1" or not release.isdigit() or int(release) not in IMAGES:
        raise Stop("The virtual Mac needs a Mac with Apple silicon and macOS 26 or 27")
    return IMAGES[int(release)]


def free_gb():
    return int(os.environ.get("VIRTUAL_MAC_FREE_GB") or shutil.disk_usage(Path.home()).free // 10**9)


def to_clear(need):
    return max(0, need + LEAVE - free_gb())


def space():
    clear = to_clear(NEED)
    return f"It needs {NEED} GB and {LEAVE} GB more have to stay free. There are {free_gb()} GB free" + (f": clear {clear} GB first" if clear else ", enough")


# The commands

def status():
    print("Where agents test Mac apps:", {"virtual": "in the virtual Mac", "screen": "on their own screen"}.get(read_answer(), "no answer yet"))
    try:
        image()
    except Stop as e:
        print(e)
        return
    print("Not set up.", space())


def setup():
    image()
    need_yes()
    if to_clear(NEED):
        raise Stop(space())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = ap.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    commands.add_parser("answer").add_argument("where", choices=["virtual", "screen"])
    commands.add_parser("setup")
    a = ap.parse_args()
    try:
        if a.command == "answer":
            save_answer(a.where)
        else:
            {"status": status, "setup": setup}[a.command]()
    except Stop as e:
        sys.exit(f"Stopped: {e}")


if __name__ == "__main__":
    main()
