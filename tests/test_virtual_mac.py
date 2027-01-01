#!/usr/bin/env python3
"""Check `virtual-mac.py` with stand-ins for Tart, in a throwaway home folder. Run: python3 tests/test_virtual_mac.py
Nothing is downloaded and no virtual Mac starts."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "template/scripts/virtual-mac.py"

# Keeps its virtual Macs as folders. A file named like a failure in the box makes that step fail.
TART = r'''#!/usr/bin/env python3
import json, os, shutil, subprocess, sys, time
from pathlib import Path
box, args = Path(os.environ["BOX"]), sys.argv[1:]
with open(box / "calls.log", "a") as log:
    log.write(" ".join(["tart", *args]) + "\n")
vms, command = box / "vms", args[0]
folder = lambda name: vms / name.replace("/", "_")
if command == "list":
    source = args[args.index("--source") + 1]
    found = [v for v in sorted(vms.iterdir()) if v.name.startswith("ghcr.io") == (source == "oci")]
    print(json.dumps([{"Name": v.name.replace("_", "/"), "Running": (v / "running").exists(), "Source": source} for v in found]))
elif command == "clone":
    source, target = map(folder, args[1:])
    if args[1].startswith("ghcr.io") and (box / "broken-download").exists():
        sys.exit("the connection was lost")
    if not source.exists():
        (source / "home").mkdir(parents=True)
    shutil.copytree(source, target)
elif command == "run":
    vm = folder(args[-1])
    (vm / "running").touch()
    while (vm / "running").exists():
        time.sleep(0.05)
elif command == "exec":
    args = [a for a in args[1:] if a != "-i"]
    vm = folder(args[0])
    if not (vm / "running").exists() or (box / "never-answers").exists():
        sys.exit("no connection")
    env = {**os.environ, "HOME": str(vm / "home"), "VM": str(vm), "PATH": f"{box}/guest:/usr/bin:/bin"}
    sys.exit(subprocess.run(args[1:], env=env, cwd=vm / "home").returncode)
elif command == "stop":
    (folder(args[1]) / "running").unlink()
elif command == "delete":
    for name in args[1:]:
        shutil.rmtree(folder(name))
elif command == "rename":
    folder(args[1]).rename(folder(args[2]))
'''
# What the fresh macOS inside does: it notes when to ask about pictures again.
SCREENCAPTURE = r'''#!/bin/sh
for file; do :; done
[ -e "$BOX/blank" ] && : > "$file" || printf '\211PNG picture' > "$file"
approvals="$HOME/Library/Group Containers/group.com.apple.replayd"
[ -e "$approvals" ] && exit 0
mkdir -p "$approvals"
plutil -create binary1 "$approvals/ScreenCaptureApprovals.plist"
plutil -insert next -date 2027-01-31T16:32:11Z "$approvals/ScreenCaptureApprovals.plist"
'''
SW_VERS = '#!/bin/sh\ncat "$BOX/version"\n'


def program(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


def new_box(tmp, name, answer=None):
    box = Path(tmp).resolve() / name
    (box / ".claude").mkdir(parents=True)
    (box / "vms").mkdir()
    (box / "version").write_text("27.2\n")
    program(box / "bin/tart", TART)
    program(box / "bin/softnet", "#!/bin/sh\n")
    (box / "bin/softnet").chmod(0o4755)
    program(box / "bin/sw_vers", SW_VERS)
    program(box / "bin/curl", '#!/bin/sh\necho "curl $*" >> "$BOX/calls.log"\nfor file; do [ "$last" = -o ] && echo "not the real one" > "$file"; last="$file"; done\n')
    program(box / "guest/screencapture", SCREENCAPTURE)
    program(box / "guest/killall", "#!/bin/sh\n")
    program(box / "guest/sudo", '#!/bin/sh\n[ "$*" = "/sbin/shutdown -h now" ] && rm "$VM/running"\n')
    if answer:
        mac(box, "answer", answer)
    return box


def mac(box, *args, free=100, ok=True):
    env = {**os.environ, "HOME": str(box), "BOX": str(box), "PATH": f"{box}/bin:/usr/bin:/bin:/usr/sbin:/sbin",
           "VIRTUAL_MAC_FREE_GB": str(free), "VIRTUAL_MAC_WAIT": "3"}
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=30)
    assert (r.returncode == 0) == ok, f"{args}: exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert "Traceback" not in r.stderr, r.stderr
    return r.stdout + r.stderr


def changed(box):
    """Everything that ran and could have changed something."""
    log = box / "calls.log"
    return [line for line in log.read_text().splitlines() if not line.startswith("tart list")] if log.exists() else []


# The answer and the space

def test_nothing_without_a_yes(tmp):
    box = new_box(tmp, "consent")
    assert "no answer yet" in mac(box, "status")
    assert "ask the owner" in mac(box, "setup", ok=False)
    mac(box, "answer", "screen")
    assert "their own screen" in mac(box, "setup", ok=False)
    assert "their own screen" in mac(box, "status")
    assert changed(box) == []


def test_space(tmp):
    box = new_box(tmp, "space", "virtual")
    for command, ok in (("status", True), ("setup", False)):
        out = mac(box, command, free=20, ok=ok)
        assert all(s in out for s in ("needs 45 GB", "20 GB free", "clear 35 GB")), out
    assert changed(box) == []
    assert "clear" not in mac(box, "status", free=55)


def test_answer_keeps_other_settings(tmp):
    box = new_box(tmp, "settings")
    file = box / ".claude/cofio.json"
    file.write_text('{"other": 1}')
    mac(box, "answer", "virtual")
    assert json.loads(file.read_text()) == {"other": 1, "tests": "virtual"}
    file.write_text('{"other": 1')  # somebody's typing mistake: say so, never write over it
    assert "can't be read" in mac(box, "answer", "screen", ok=False)
    assert file.read_text() == '{"other": 1'


def test_another_computer(tmp):
    box = new_box(tmp, "old", "virtual")
    (box / "version").write_text("15.6\n")
    assert "macOS 26 or 27" in mac(box, "setup", ok=False)
    assert "macOS 26 or 27" in mac(box, "status")
    assert changed(box) == []


if __name__ == "__main__":
    if sys.platform != "darwin":
        sys.exit(print("skipped: a virtual Mac needs a Mac"))
    with tempfile.TemporaryDirectory() as tmp:
        for name, test in list(globals().items()):
            if name.startswith("test_") and (len(sys.argv) < 2 or name in sys.argv[1:]):
                test(tmp)
    print("ok")
