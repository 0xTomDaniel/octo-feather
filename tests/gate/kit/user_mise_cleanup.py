"""tests/user-mise.sh's clean-up when the fixture's unmount fails (#1385; owner ruling 2026-11-28
#1343: a failed teardown names its cause in the gate's output, never replacing a run's status).

held: `tests/user-mise.sh --gate DIR` (outside Herdr, USER_MISE_HERDR=none: no slot taken) over a
suite whose passing test leaves a process behind, detached from the gate, holding a mount (its cwd
there, that dir open as its fd 3): the fixture HOME itself, or a bind below it (#1453). The unmount
fails; the output names umount's own error, for whichever mount at or under the fixture HOME
umount -R met busy first (never pinned: #1450), and the holder (pid, command line, cwd, the open
dir); the lazy fallback takes the mount off, so the run exits with the gate's own status: 0, and 1
with one more test failing (never umount's 32). Each holder killed after. Linux only: unshare."""

from __future__ import annotations

import contextlib
import os
import re
import signal
from itertools import product
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main, pnpm_store, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

# The suite's one passing test: the holder started in HOME/SUB (its cwd, and that dir open as its
# fd 3), its pid written to PID.
HELD = """import os, subprocess
from pathlib import Path

def test_leaves_a_holder():
    where = os.path.join(os.environ["HOME"], {sub!r}).rstrip("/")
    os.dup2(fd := os.open(where, os.O_RDONLY), 3, inheritable=True)
    os.close(fd)
    null = subprocess.DEVNULL
    p = subprocess.Popen(["sleep", "300"], cwd=where, start_new_session=True, pass_fds=(3,),
                         stdin=null, stdout=null, stderr=null)
    os.close(3)
    Path({pid!r}).write_text(str(p.pid))
"""
# Where the holder sits: the fixture HOME itself, busy first; a bind below it (uv's Pythons, bound
# there by tests/lib/user-mise.sh), busy first, umount -R unmounting the mounts below first.
ORDERS = (("home", ""), ("nested", ".local/share/uv/python"))
RED = "\ndef test_red(): assert 0\n"
# umount's own error, as the clean-up prints it: the first busy mount umount -R meets, at or under
# the fixture HOME.
BUSY = re.compile(r"^user-mise: clean-up: umount: (.+): target is busy\.$", re.MULTILINE)


def held(s: Scratch) -> None:
    s.env |= tool_homes() | {"npm_config_store_dir": pnpm_store(), "USER_MISE_HERDR": "none"}
    home = str(s.home.resolve())
    pids: list[Path] = []
    try:
        for (order, sub), (rc, extra, said) in product(
            ORDERS, ((0, "", "1 passed"), (1, RED, "1 failed, 1 passed"))
        ):
            where = f"{home}/{sub}".rstrip("/")
            pids.append(pid := s.root / f"holder-{order}{rc}.pid")
            suite = s.root / f"held-{order}{rc}"
            suite.mkdir()
            (suite / "pytest.ini").write_text("[pytest]\naddopts = -p no:cacheprovider\n")
            (suite / "test_held.py").write_text(HELD.format(sub=sub, pid=str(pid)) + extra)
            cmd = [str(ROOT / "tests" / "user-mise.sh"), "--gate", str(suite)]
            ran = s.run(cmd, want=rc)
            out = ran.out + ran.err
            busy = BUSY.findall(out)
            assert len(busy) == 1, out
            assert busy[0] == home or busy[0].startswith(f"{home}/"), out
            for want in (
                said,
                (
                    f"holder pid {pid.read_text()} (sleep 300): lives in the fixture's mount "
                    f"namespace; cwd {where}; fd 3 {where}"
                ),
                (
                    f"user-mise: clean-up: {home} taken off by the lazy fallback (umount -R -l) "
                    f"after the report; the run's own exit status {rc} stands"
                ),
            ):
                assert want in out, out
    finally:
        for pid in pids:
            with contextlib.suppress(ProcessLookupError, FileNotFoundError):
                os.kill(int(pid.read_text()), signal.SIGKILL)


if __name__ == "__main__":
    main(held)
