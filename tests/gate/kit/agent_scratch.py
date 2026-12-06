"""The scenarios of tests/gate/kit/test_agent_scratch.py, this file their command (testkit.main):
each factory agent's TMPDIR is its own marked scratch root for its life (#1514; owner ruling
2026-12-06 #694), end to end through herdr-spawn, herdr-close and octo-feather-scratch in a copy of
the kit, with the testkit's Herdr and systemd stand-ins and real processes standing in for each
pane's Pi, its environment the tab's (lane_stale.Factory: what each stands for). The factory dir is
the scenario's own (OCTO_FEATHER_SCRATCH, testkit.Scratch).

closed (the demo): two agents spawned; `list` shows each root, kind agent, its pane, live; a file
one writes in its TMPDIR is gone after herdr-close of its tab, the other's root kept; the other's
gone after herdr-close of the space.
parked: an agent parked keeps its root through `sweep`, listed parked; resumed, its TMPDIR is that
root again, the file still there, listed live at its new pane.
killed: an agent whose tab closed and Pi died without herdr-close leaves its root stale; `sweep`
removes it, naming it, and leaves a live agent's root.
close_in_use: `close SESSION` while a process has its TMPDIR in the root leaves it, named; once
that process ended, close removes it (code review on 363a74af).
expired: a root parked 15 days ago is removed by `sweep`, named parked; one parked 13 days ago
stays; the first agent resumed gets a new root."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import cast

from lane_stale import Factory
from testkit import Scratch, main

MARKER = ".octo-feather-scratch.json"  # the marker (octo-feather-scratch --help, Files)
HOUR = 3600
DAY = 86400


def tmpdir(f: Factory, pane: str) -> Path:
    """The TMPDIR herdr-spawn gave PANE's agent (its tab's environment)."""
    return Path(cast("dict[str, str]", f.agents()[pane]["env"])["TMPDIR"])


def aged(root: Path, seconds: float = HOUR) -> None:
    """ROOT's marker SECONDS old (an hour), as an agent started or parked then leaves it."""
    then = time.time() - seconds
    os.utime(root / MARKER, (then, then))


def scratch(f: Factory, *args: str) -> str:
    """`octo-feather-scratch ARGS` of the kit copy: stdout, then stderr."""
    ran = f.s.run([str(f.kit / "scripts" / "octo-feather-scratch"), *args])
    return f"{ran.out}\n{ran.err}"


def row(listed: str, root: Path) -> list[str]:
    """ROOT's line in `list`, split on blanks; [] when not listed."""
    none: list[str] = []
    return next((ln.split() for ln in listed.splitlines() if ln.endswith(str(root))), none)


def herdr_close(f: Factory, *args: str) -> None:
    f.s.run([str(f.kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-close"), *args])


def closed(s: Scratch) -> None:
    f = Factory(s)
    factory = s.root / "factory"
    try:
        a, b = f.launch("implementer-a"), f.launch("implementer-b")
        ta, tb = tmpdir(f, a), tmpdir(f, b)
        assert ta != tb, ta
        assert ta.parent == tb.parent == factory, f"{ta}, {tb}: want roots in {factory}"
        (ta / "spill.txt").write_text("Pi's tool output\n")
        listed = scratch(f, "list")
        sys.stdout.write(f"octo-feather-scratch list:\n{listed}\n")  # the demo's
        for pane, root in ((a, ta), (b, tb)):
            got = row(listed, root)
            assert got[:1] == ["agent"], f"{root}: want kind agent: {listed}"
            assert f"{pane})" in got, f"{root}: want pane {pane}: {listed}"
            assert "live" in got, f"{root}: want it live: {listed}"
        herdr_close(f, cast("str", f.agents()[a]["tab_id"]))
        assert not ta.exists(), f"{ta} kept after its tab closed"
        assert tb.is_dir(), f"{tb} removed by another agent's close"
        herdr_close(f, "w1")
        assert not tb.exists(), f"{tb} kept after its space closed"
        sys.stdout.write(f"after herdr-close:\n{scratch(f, 'list')}\n")
    finally:
        f.close()


def parked(s: Scratch) -> None:
    f = Factory(s)
    try:
        a = f.launch("implementer-a")
        root, session = tmpdir(f, a), f.session(a)
        (root / "notes.md").write_text("half done\n")
        herdr_close(f, "--park", a)
        assert root.is_dir(), f"{root} removed by park"
        aged(root)
        swept = scratch(f, "sweep")
        assert (root / "notes.md").is_file(), f"{root} swept while parked: {swept}"
        assert "parked" in row(scratch(f, "list"), root), scratch(f, "list")
        spawn = f.kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
        args = ["--workspace", "w1", "--name", "implementer-a", "--role", "implementer"]
        out = s.run([str(spawn), *args, "--cwd", str(f.wt), "--resume", session]).out
        pane = dict(x.split("=", 1) for x in out.split())["pane"]
        assert pane != a, out
        assert tmpdir(f, pane) == root, f"resumed TMPDIR {tmpdir(f, pane)}, want {root}"
        assert (root / "notes.md").read_text() == "half done\n"
        env = cast("dict[str, str]", f.agents()[pane]["env"])
        f.pi("--session-id", session, env={"TMPDIR": env["TMPDIR"]})
        got = row(scratch(f, "list"), root)
        assert f"{pane})" in got, f"want {root} at {pane}: {got}"
        assert "live" in got, f"want {root} live: {got}"
    finally:
        f.close()


def resume(f: Factory, session: str) -> str:
    """SESSION resumed by herdr-spawn --resume in w1; its pane."""
    spawn = f.kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
    args = ["--workspace", "w1", "--name", "implementer-a", "--role", "implementer"]
    out = f.s.run([str(spawn), *args, "--cwd", str(f.wt), "--resume", session]).out
    return dict(x.split("=", 1) for x in out.split())["pane"]


def expired(s: Scratch) -> None:
    f = Factory(s)
    try:
        a, b = f.launch("implementer-a"), f.launch("implementer-b")
        ta, tb, session = tmpdir(f, a), tmpdir(f, b), f.session(a)
        herdr_close(f, "--park", a)
        herdr_close(f, "--park", b)
        aged(ta, 15 * DAY)
        aged(tb, 13 * DAY)
        swept = scratch(f, "sweep")
        assert not ta.exists(), f"{ta} parked 15 days ago kept by sweep: {swept}"
        assert f"removed {ta} (" in swept, swept
        assert "parked" in swept, f"want the removal to say it was parked: {swept}"
        assert tb.is_dir(), f"{tb} parked 13 days ago swept: {swept}"
        pane = resume(f, session)
        got = tmpdir(f, pane)
        assert got.is_dir(), f"resumed after expiry: TMPDIR {got} not made"
        assert got != ta, f"resumed after expiry got the removed root {ta}"
    finally:
        f.close()


def close_in_use(s: Scratch) -> None:
    f = Factory(s)
    cmd = str(f.kit / "scripts" / "octo-feather-scratch")
    root = Path(s.run([cmd, "agent", "S-in-use", "--pane", "w1:p9"]).out)
    sleep = [sys.executable, "-c", "import time; time.sleep(60)"]
    user = subprocess.Popen(sleep, env=s.env | {"TMPDIR": str(root)}, cwd="/")
    try:
        ran = s.run([cmd, "close", "S-in-use"])
        assert root.is_dir(), f"{root} removed by close while pid {user.pid} uses it: {ran.err}"
        assert f"{root} left: in use" in ran.err, f"want the left root named: {ran.err}"
        assert f"pid {user.pid}" in ran.err, f"want its user named: {ran.err}"
    finally:
        user.kill()
        user.wait()
    ran = s.run([cmd, "close", "S-in-use"])
    assert not root.exists(), f"{root} kept by close once its user ended: {ran.err}"


def killed(s: Scratch) -> None:
    f = Factory(s)
    try:
        a, b = f.launch("implementer-a"), f.launch("implementer-b")
        ta, tb = tmpdir(f, a), tmpdir(f, b)
        (ta / "spill.txt").write_text("Pi's tool output\n")
        # A's tab closed by Herdr alone (no herdr-close), its Pi killed
        g = f.agents()[a]
        pi = next(p for p in f.procs if p.pid == g["pi_pid"])
        s.run(["herdr", "tab", "close", cast("str", g["tab_id"])])
        os.kill(pi.pid, signal.SIGKILL)
        pi.wait()
        aged(ta)
        aged(tb)
        listed = scratch(f, "list")
        assert "stale" in row(listed, ta), f"want {ta} stale: {listed}"
        swept = scratch(f, "sweep")
        assert not ta.exists(), f"{ta} kept by sweep: {swept}"
        assert f"removed {ta} (" in swept, swept
        assert tb.is_dir(), f"a live agent's root {tb} swept: {swept}"
    finally:
        f.close()


if __name__ == "__main__":
    main(closed, parked, expired, close_in_use, killed)
