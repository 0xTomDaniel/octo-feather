"""The scenarios of tests/gate/kit/test_park_scratch.py, this file their command (testkit.main): a
park bounds the agent's scratch root, and a sweep removes the parked roots of this Herdr session's
closed lanes (comms spec #roles-park, #acceptance-park-scratch; octo-feather-scratch --help, Agent
roots), end to end through herdr-close --park, herdr-spawn --resume and octo-feather-scratch.
Each world's factory dir and state dir are its own (OCTO_FEATHER_SCRATCH, XDG_STATE_HOME), never
the box's.

parked_bounded (the demo; run in a box of its own where the scan sees, testkit.own_box): an agent
whose root holds two large dirs, a small dir and small files is parked: herdr-close --park names
both large dirs dropped with their sizes, the root is at or under the bound, the small entries stay;
resumed, the agent's TMPDIR is that same root, its notes there, a new file written beside them,
and `list` shows it live.
kept_whole: a root under the bound is kept whole, said; a root a process outside the agent still
uses is kept whole, named with that user, the agent parked all the same (its tab closed, exit 0).
swept_closed: `sweep` removes the parked root an archived lane's log of this Herdr session names,
naming it with that lane; keeps one an open lane's log names too, one the director's log names
too, one only another Herdr session's archived log names, and one whose working directory is gone
that no archived log names.
swept_blind: the same world swept in a box where the scan is blind (testkit.own_box, no seeing
stand-in): every root kept, the blind reason named."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

from agent_scratch import aged, resume, row, scratch, tmpdir
from lane_stale import Factory
from testkit import ROOT, Scratch, main, unroute
from testkit.own_box import boxed, seeing

MB = 1 << 20
BOUND = 16 * MB  # octo-feather-scratch --help, park: a parked root's bound
SCRATCH = str(ROOT / "scripts" / "octo-feather-scratch")


def show(line: str) -> None:
    """One observation on stdout, for the demo's output."""
    sys.stdout.write(line + "\n")


def fill(p: Path, mib: int) -> None:
    """P a file of MIB MiB, its blocks written (no sparse file: du counts it whole)."""
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("wb") as out:
        for _ in range(mib):
            out.write(b"\1" * MB)


def du(root: Path) -> int:
    """ROOT's disk use in bytes, as du counts it."""
    got = subprocess.run(["du", "-skx", str(root)], capture_output=True, text=True, check=True)  # noqa: S607
    return int(got.stdout.split()[0]) * 1024


def parked_bounded(s: Scratch) -> None:
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    f = Factory(s)
    seeing(f.kit)
    try:
        a = f.launch("implementer-a")
        root, session = tmpdir(f, a), f.session(a)
        fill(root / "repo-copy" / "pack", 24)  # a large copy
        fill(root / "build" / "out", 18)
        (root / "pi-out").mkdir()
        (root / "pi-out" / "bash-1.log").write_text("tool output\n")
        (root / "notes.md").write_text("half done\n")
        (root / "todo.txt").write_text("rerun the gate\n")
        err = s.run([str(f.kit / ".agents/skills/herdr-comms/assets/herdr-close"), "--park", a]).err
        show(f"herdr-close --park {a}:\n{err}")
        listed = scratch(f, "list")
        show(f"octo-feather-scratch list:\n{listed}")
        assert "repo-copy (24.0 MB)" in err, f"want the large copy named dropped, sized: {err}"
        assert "build (18.0 MB)" in err, f"want the other large dir named dropped, sized: {err}"
        assert du(root) <= BOUND, f"{root} holds {du(root)} bytes after park, over {BOUND}"
        assert not (root / "repo-copy").exists(), f"{root}/repo-copy kept"
        assert not (root / "build").exists(), f"{root}/build kept"
        assert (root / "pi-out" / "bash-1.log").read_text() == "tool output\n"
        assert (root / "todo.txt").is_file(), f"{root}/todo.txt dropped"
        assert "parked" in row(listed, root), listed
        pane = resume(f, session)
        assert tmpdir(f, pane) == root, f"resumed TMPDIR {tmpdir(f, pane)}, want {root}"
        assert (root / "notes.md").read_text() == "half done\n", "notes lost"
        (root / "notes-2.md").write_text("resumed\n")
        env = cast("dict[str, str]", f.agents()[pane]["env"])
        f.pi("--session-id", session, env={"TMPDIR": env["TMPDIR"]})
        listed = scratch(f, "list")
        show(f"resumed at {pane}; octo-feather-scratch list:\n{listed}")
        assert "live" in row(listed, root), f"want {root} live: {listed}"
    finally:
        f.close()


def kept_whole(s: Scratch) -> None:
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    f = Factory(s)
    user: subprocess.Popen[bytes] | None = None
    try:
        a, b = f.launch("implementer-a"), f.launch("implementer-b")
        small, used = tmpdir(f, a), tmpdir(f, b)
        fill(small / "cache" / "blob", 2)
        (small / "notes.md").write_text("small\n")
        fill(used / "repo-copy" / "pack", 20)
        sleep = [sys.executable, "-c", "import time; time.sleep(60)"]
        user = subprocess.Popen(sleep, env=s.env | {"TMPDIR": str(used)}, cwd="/")
        close = str(f.kit / ".agents/skills/herdr-comms/assets/herdr-close")
        err = s.run([close, "--park", a]).err
        assert (small / "cache" / "blob").is_file(), f"{small} trimmed under the bound: {err}"
        assert f"{small}" in err, f"want the small root named: {err}"
        assert "kept whole" in err, f"want it said kept whole: {err}"
        err = s.run([close, "--park", b]).err
        assert (used / "repo-copy" / "pack").is_file(), f"{used} trimmed while in use: {err}"
        assert f"{used}" in err, f"want the used root named: {err}"
        assert f"pid {user.pid}" in err, f"want its user named: {err}"
        assert b not in f.agents(), f"{b} not parked: its tab still open"
        assert "parked" in row(scratch(f, "list"), used)
    finally:
        if user is not None:
            user.kill()
            user.wait()
        f.close()


def line(session: str, pane: str) -> str:
    """A parked line naming SESSION (comms spec #handoff-fields, parked)."""
    got = {"at": "2026-12-20T00:00:00Z", "kind": "parked", "pane": pane, "session": session}
    return json.dumps(got | {"name": f"implementer-{session}", "role": "implementer"}) + "\n"


def world(s: Scratch) -> dict[str, Path]:
    """S's state (XDG_STATE_HOME its own, the default Herdr session) and five parked agent roots,
    each an hour old, by session: CLOSED only an archived lane's log names; OPEN an archived and
    an open lane's; DIRECTOR an archived lane's and the director's; OTHER only another Herdr
    session's archived lane; GONE none, its working directory removed."""
    unroute(s)
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    top = s.root / "state" / "octo-feather"
    other = top / "sessions" / "other" / "lanes" / "archive"
    for d in (top / "lanes" / "archive", other):
        d.mkdir(parents=True)
    gone = s.root / "gone-wt"
    gone.mkdir()
    roots: dict[str, Path] = {}
    for n, session in enumerate(("CLOSED", "OPEN", "DIRECTOR", "OTHER", "GONE"), 2):
        cwd = gone if session == "GONE" else s.root
        out = s.run([SCRATCH, "agent", session, "--pane", f"w1:p{n}"], cwd=cwd).out
        roots[session] = Path(out)
        (roots[session] / "notes.md").write_text(f"{session}\n")
        s.run([SCRATCH, "park", session])
        aged(roots[session])
    shutil.rmtree(gone)
    # The logs last: each `agent` above sweeps first.
    (top / "lanes" / "archive" / "gh5.handoffs.jsonl").write_text(
        line("CLOSED", "w1:p2") + line("OPEN", "w1:p3") + line("DIRECTOR", "w1:p4")
    )
    (top / "lanes" / "gh6.toml").write_text('issue = "6"\nsupervisor = "w2:p1"\n')
    (top / "lanes" / "gh6.handoffs.jsonl").write_text(line("OPEN", "w2:p2"))
    (top / "director.handoffs.jsonl").write_text(line("DIRECTOR", "w0:p2"))
    (other / "gh9.handoffs.jsonl").write_text(line("OTHER", "w1:p2"))
    return roots


def swept_closed(s: Scratch) -> None:
    roots = world(s)
    err = s.run([SCRATCH, "sweep"]).err
    show(f"octo-feather-scratch sweep:\n{err}")
    closed = roots.pop("CLOSED")
    assert not closed.exists(), f"{closed}, parked in archived lane gh5 only, kept: {err}"
    said = next((x for x in err.splitlines() if f"removed {closed} (" in x), "")
    assert "gh5" in said, f"want its removal named with lane gh5: {err}"
    for session, root in roots.items():
        assert (root / "notes.md").is_file(), f"{session}'s root {root} swept: {err}"


def swept_blind(s: Scratch) -> None:
    roots = world(s)
    err = s.run([SCRATCH, "sweep"]).err
    for session, root in roots.items():
        assert (root / "notes.md").is_file(), f"{session}'s root {root} swept blind: {err}"
    assert "blind" in err, f"want the blind sweep to say so: {err}"


def in_own_box(s: Scratch, name: str) -> None:
    """Scenario NAME run in a box of its own (testkit.own_box boxed): a fresh /proc holding only
    its processes."""
    del s
    boxed(__file__, name)


if __name__ == "__main__":
    main(parked_bounded, kept_whole, swept_closed, swept_blind, in_own_box)
