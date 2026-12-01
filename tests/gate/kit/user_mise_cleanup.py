"""tests/user-mise.sh's clean-up when the fixture's unmount fails (#1385; owner ruling 2026-11-28
#1343: a failed teardown names its cause in the gate's output, never replacing a run's status).

held: `tests/user-mise.sh --gate DIR` (outside Herdr, USER_MISE_HERDR=none: no slot taken) over a
suite whose passing test leaves a process behind, detached from the gate, holding the fixture
HOME (its cwd there, a file there open as its fd 3). The unmount fails; the output names umount's
own error and the holder (pid, command line, cwd, the open file); the lazy fallback takes the
mount off, so the run exits with the gate's own status: 0, and 1 with one more test failing (never
umount's 32). Each holder killed after. Linux only: unshare."""

from __future__ import annotations

import contextlib
import os
import signal
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main, pnpm_store, tool_homes

if TYPE_CHECKING:
    from pathlib import Path

# The suite's one passing test: the holder started, its pid written to PID.
HELD = """import os, subprocess
from pathlib import Path

def test_leaves_a_holder():
    home = os.environ["HOME"]
    with open(os.path.join(home, "held"), "w") as f:
        os.dup2(f.fileno(), 3, inheritable=True)
        null = subprocess.DEVNULL
        p = subprocess.Popen(["sleep", "300"], cwd=home, start_new_session=True, pass_fds=(3,),
                             stdin=null, stdout=null, stderr=null)
        os.close(3)
    Path({pid!r}).write_text(str(p.pid))
"""
RED = "\ndef test_red(): assert 0\n"


def held(s: Scratch) -> None:
    s.env |= tool_homes() | {"npm_config_store_dir": pnpm_store(), "USER_MISE_HERDR": "none"}
    home = str(s.home.resolve())
    pids: list[Path] = []
    try:
        for rc, extra, said in ((0, "", "1 passed"), (1, RED, "1 failed, 1 passed")):
            pids.append(pid := s.root / f"holder{rc}.pid")
            suite = s.root / f"held{rc}"
            suite.mkdir()
            (suite / "pytest.ini").write_text("[pytest]\naddopts = -p no:cacheprovider\n")
            (suite / "test_held.py").write_text(HELD.format(pid=str(pid)) + extra)
            cmd = [str(ROOT / "tests" / "user-mise.sh"), "--gate", str(suite)]
            ran = s.run(cmd, want=rc)
            out = ran.out + ran.err
            for want in (
                said,
                f"user-mise: clean-up: umount: {home}: target is busy",
                (
                    f"holder pid {pid.read_text()} (sleep 300): lives in the fixture's mount "
                    f"namespace; cwd {home}; fd 3 {home}/held"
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
