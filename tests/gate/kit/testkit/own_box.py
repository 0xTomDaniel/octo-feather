"""A scenario in a box of its own where octo-feather-scratch's /proc scan really sees (#1890).

What it stands for. The qc sandbox runs a claimed case in user and PID namespaces of its own, where
octo-feather-scratch's blind() rightly finds the scan blind (octo-feather-scratch --help, Blind;
#1602), so no root is ever removed there. boxed() re-runs a whole scenario (its file's own command,
testkit.main) under `unshare --user --map-current-user --keep-caps --pid --fork --mount
--mount-proc`: a fresh /proc that holds the case's processes only, every one of them in that one
user namespace, as this user, so each /proc read the scan makes (cwd, fds, maps, environ) is really
allowed and really sees every process that could use a root. What the scan finds is real: a root a
case's process uses is kept because that process uses it.

seeing() then stands in only blind()'s two identity facts, for each octo-feather-scratch process of
a kit copy: its script is replaced by SEEING, which takes a mount namespace of its own, binds
`0 0 4294967295` over its own /proc/PID/uid_map and its status with a one-id NSpid over its own
/proc/PID/status, then execs the real script (exec keeps the pid, so the binds are what it reads as
/proc/self). Nothing else of /proc is touched, and no other process sees the binds.

What it does not prove: blind() itself, that a scan in another user or PID namespace is blind and
leaves every root (tests/gate/kit/scratch_blind.py proves that); nor that the box's own namespaces
are the box's identity map. A case run in boxed() without seeing() is blind, and shows it.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

SCRATCH = "octo-feather-scratch"
REAL = f"{SCRATCH}.real"  # the kit copy's own script, beside its stand-in (same kit dir)
BOX = (
    "--user",
    "--map-current-user",
    "--keep-caps",  # its mounts: SEEING's own mount namespace, as this user
    "--pid",
    "--fork",
    "--mount",
    "--mount-proc",
    "--propagation",
    "private",
)

# The kit copy's octo-feather-scratch: run as a command, the stand-in, then the real script in its
# place; loaded as a module by path (post_merge _load), the real script's code in this module.
SEEING = '''#!/usr/bin/env python3
"""testkit own_box SEEING (tests/gate/kit/testkit/own_box.py): blind()'s two identity facts stood
in for this process, then the real octo-feather-scratch beside it."""
import importlib.machinery
import os
import re
import subprocess
import sys
from pathlib import Path

REAL = Path(__file__).with_name("{real}")
if __name__ == "__main__":
    pid = os.getpid()
    os.unshare(os.CLONE_NEWNS)
    subprocess.run(["mount", "--make-rprivate", "/"], check=True)
    facts = Path("{facts}", str(pid))
    facts.mkdir(parents=True, exist_ok=True)
    (facts / "uid_map").write_text("         0          0 4294967295\\n")
    own = Path(f"/proc/{{pid}}/status").read_text()
    (facts / "status").write_text(re.sub(r"^NSpid:.*$", f"NSpid:\\t{{pid}}", own, flags=re.M))
    for name in ("uid_map", "status"):
        at = f"/proc/{{pid}}/{{name}}"
        subprocess.run(["mount", "--bind", str(facts / name), at], check=True)
    os.execv(sys.executable, [sys.executable, str(REAL), *sys.argv[1:]])
else:
    importlib.machinery.SourceFileLoader(__name__, str(REAL)).exec_module(sys.modules[__name__])
'''


def boxed(file: str, name: str, *args: str) -> None:
    """Scenario NAME of FILE (testkit.main) run in its own box (module docstring), its output
    passed through; its failure this one's."""
    unshare = shutil.which("unshare", path="/usr/bin:/bin") or "unshare"
    p = subprocess.run([unshare, *BOX, sys.executable, file, name, *args], check=False)
    if p.returncode:
        raise SystemExit(p.returncode)


def private_tmp(file: str, name: str, *args: str) -> None:
    """Scenario NAME of FILE run as boxed() runs it, on a /tmp of its own: an empty tmpfs mounted
    over /tmp in the box's mount namespace before the scenario starts (its world made there:
    TMPDIR=/tmp), so the factory's scratch folder, /tmp/of-UID (scripts/octo-feather-scratch
    --help, Files), is the scenario's own, empty at its start, and goes with the box. What it
    stands for: the box's real factory folder, which no case may touch (#1896)."""
    unshare = shutil.which("unshare", path="/usr/bin:/bin") or "unshare"
    body = 'mount -t tmpfs -o mode=1777 tmpfs /tmp && TMPDIR=/tmp exec "$0" "$@"'
    cmd = [unshare, *BOX, "sh", "-c", body, sys.executable, file, name, *args]
    p = subprocess.run(cmd, check=False)
    if p.returncode:
        raise SystemExit(p.returncode)


def seeing(kit: Path) -> None:
    """Kit copy KIT's octo-feather-scratch replaced by SEEING, its own script kept beside it (moved,
    never written: a copy's scripts may be hard links to the kit's); the stood-in facts under
    KIT/own-box/<pid>."""
    scripts = kit / "scripts"
    (scripts / SCRATCH).rename(scripts / REAL)
    (scripts / SCRATCH).write_text(SEEING.format(real=REAL, facts=kit / "own-box"))
    (scripts / SCRATCH).chmod(0o755)
