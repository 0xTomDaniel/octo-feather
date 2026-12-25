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
swept_open_unread (torn, bare, gone): an open lane's record unread leaves every parked root on
the closed-lane ground, named; one vanished between the listing and the read is no open lane.
trim_unlogged: the scratch log read-only, a park over the bound drops nothing, says so, and is
a park all the same.
swept_on_run (the run's sweep's demo): the sweep `octo-feather-scratch run gate -- true` starts
with removes the parked root of an archived lane whose teardown ended ok and of one with no
post-merge record, each named with its lane; keeps one whose lane's teardown is pending, stopped
or whose record is unreadable (named), one an open lane's or the director's log names too, a
shared supervisor's whose pane an open lane's record names, one only another Herdr session's log
names, and one whose working directory is gone that no archived log names.
swept_damaged (open, director, archived): a line of an open lane's log or of the director's that
is no JSON object (the line naming OPEN or DIRECTOR, cut short) leaves every parked root on the
closed-lane ground, that log named, `list` naming it unread; one in an archived lane's log only
names fewer, the closed lanes' roots removed as without it.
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


def removals(s: Scratch) -> list[str]:
    """The removal lines of S's own scratch log (octo-feather-scratch --help, Removal log)."""
    log = s.root / "state" / "octo-feather" / "scratch-memory.log"
    got = log.read_text().splitlines() if log.is_file() else []
    return [x for x in got if " removal: octo-feather-scratch: removes " in x]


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
        logged = removals(s)
        show("scratch log removal lines:\n" + "\n".join(logged))
        for entry in ("repo-copy", "build"):
            got = [x for x in logged if f"removes {root / entry} (" in x]
            assert len(got) == 1, f"want one line for {entry} before its drop: {logged}"
            assert "park --trim" in got[0], f"want the rule named: {got[0]}"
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


def trim_unlogged(s: Scratch) -> None:
    """The scratch log read-only: a park drops nothing of a root over the bound, says so, and is
    a park all the same (exit 0, its tab closed, its root parked)."""
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    f = Factory(s)
    log = s.root / "state" / "octo-feather" / "scratch-memory.log"
    try:
        a = f.launch("implementer-a")
        root = tmpdir(f, a)
        fill(root / "repo-copy" / "pack", 20)
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text("")
        log.chmod(0o444)
        close = str(f.kit / ".agents/skills/herdr-comms/assets/herdr-close")
        err = s.run([close, "--park", a]).err
        assert (root / "repo-copy" / "pack").is_file(), f"dropped unlogged: {err}"
        assert "unwritable" in err, f"want the unlogged drop said: {err}"
        assert a not in f.agents(), f"{a} not parked: its tab still open"
        assert "parked" in row(scratch(f, "list"), root)
        assert log.read_text() == "", log.read_text()
    finally:
        if log.exists():
            log.chmod(0o644)
        f.close()


def line(session: str, pane: str) -> str:
    """A parked line naming SESSION (comms spec #handoff-fields, parked)."""
    got = {"at": "2026-12-20T00:00:00Z", "kind": "parked", "pane": pane, "session": session}
    return json.dumps(got | {"name": f"implementer-{session}", "role": "implementer"}) + "\n"


# Each parked root's session, its pane, and the archived lane whose log names it, if any.
ROOTS = {
    "CLOSED": ("w1:p2", "gh5"),  # its lane's teardown ended ok: removed
    "NOREC": ("w1:p3", "gh2"),  # its lane has no post-merge record: removed
    "PENDING": ("w1:p4", "gh4"),  # its lane's teardown not yet run: kept
    "STOPPED": ("w1:p5", "gh3"),  # its lane's teardown stopped: kept
    "UNREAD": ("w1:p6", "gh1"),  # its lane's post-merge record unreadable: kept, named
    "OPEN": ("w1:p7", "gh5"),  # an open lane's log names it too: kept
    "DIRECTOR": ("w1:p8", "gh5"),  # the director's log names it too: kept
    "SHARED": ("w2:p1", "gh5"),  # its pane open lane gh6's supervisor: kept
    "OTHER": ("w1:p9", ""),  # only another Herdr session's archived lane names it: kept
    "GONE": ("w1:p10", ""),  # no log names it, its working directory gone: kept
}
SWEPT = ("CLOSED", "NOREC")


def record(lane: str, teardown: str | None) -> str:
    """LANE's post-merge record (scripts/post_merge.py, Record): steps 1-7 ok, then step 8
    teardown with outcome TEARDOWN, or none."""
    steps = [
        {"number": n, "name": name, "outcome": "ok", "line": "ok", "at": "2026-12-20T00:00:00Z"}
        for n, name in enumerate(
            ("merged", "main CI", "kit refresh", "checkout", "coverage map", "stale agents"), 1
        )
    ]
    steps.append(steps[-1] | {"number": 7, "name": "tell supervisors"})
    if teardown is not None:
        steps.append(steps[-1] | {"number": 8, "name": "teardown", "outcome": teardown})
    got = {"lane": lane, "pr": 7, "head": "a" * 40, "merge": "b" * 40, "base": "main"}
    return json.dumps(got | {"steps": steps})


def world(s: Scratch) -> dict[str, Path]:
    """S's state (XDG_STATE_HOME its own, the default Herdr session) and a parked agent root per
    ROOTS session, each an hour old, the hand-off logs and post-merge records ROOTS says."""
    unroute(s)
    s.env["XDG_STATE_HOME"] = str(s.root / "state")
    top = s.root / "state" / "octo-feather"
    other = top / "sessions" / "other" / "lanes" / "archive"
    for d in (top / "lanes" / "archive", other, top / "post-merge"):
        d.mkdir(parents=True)
    gone = s.root / "gone-wt"
    gone.mkdir()
    roots: dict[str, Path] = {}
    for session, (pane, _) in ROOTS.items():
        cwd = gone if session == "GONE" else s.root
        out = s.run([SCRATCH, "agent", session, "--pane", pane], cwd=cwd).out
        roots[session] = Path(out)
        (roots[session] / "notes.md").write_text(f"{session}\n")
        s.run([SCRATCH, "park", session])
        aged(roots[session])
    shutil.rmtree(gone)
    for session, (pane, lane) in ROOTS.items():
        if lane:
            with (top / "lanes" / "archive" / f"{lane}.handoffs.jsonl").open("a") as f:
                f.write(line(session, pane))
    pm = top / "post-merge"
    (pm / "gh5.json").write_text(record("gh5", "ok"))
    (pm / "gh4.json").write_text(record("gh4", None))
    (pm / "gh3.json").write_text(record("gh3", "stopped"))
    (pm / "gh1.json").write_text("{")
    (top / "lanes" / "gh6.toml").write_text('issue = "6"\nsupervisor = "w2:p1"\n')
    (top / "lanes" / "gh6.handoffs.jsonl").write_text(line("OPEN", "w2:p2"))
    (top / "director.handoffs.jsonl").write_text(line("DIRECTOR", "w0:p2"))
    (other / "gh9.handoffs.jsonl").write_text(line("OTHER", "w1:p2"))
    return roots


def swept_on_run(s: Scratch) -> None:
    """The demo of the run's sweep: `octo-feather-scratch run gate -- true` in world(s)."""
    roots = world(s)
    err = s.run([SCRATCH, "run", "gate", "--", "true"]).err
    show(f"octo-feather-scratch run gate -- true:\n{err}")
    for session in SWEPT:
        root, lane = roots.pop(session), ROOTS[session][1]
        assert not root.exists(), f"{session}'s root {root}, of closed lane {lane}, kept: {err}"
        said = next((x for x in err.splitlines() if f"removed {root} (" in x), "")
        assert f"lane {lane}" in said, f"want {root}'s removal named with lane {lane}: {err}"
    for session, root in roots.items():
        assert (root / "notes.md").is_file(), f"{session}'s root {root} swept: {err}"
    assert "gh1" in err, f"want lane gh1's unreadable post-merge record named: {err}"
    logged = removals(s)
    for session in SWEPT:
        lane = ROOTS[session][1]
        got = [x for x in logged if f"; closed lane {lane} (the closed-lane rule" in x]
        assert got, (
            f"want {session}'s removal logged with the closed-lane rule, lane {lane}: {logged}"
        )


def swept_open_unread(s: Scratch, what: str) -> None:
    """world(s) with open lane gh8's record WHAT: `torn` (no TOML) or `bare` (no supervisor key):
    the run's sweep leaves every parked root on the closed-lane ground, naming gh8's record; or
    `gone` (a record vanished between the listing and the read: a dangling link): no error, the
    closed lanes' roots removed as without it."""
    roots = world(s)
    rec = s.root / "state" / "octo-feather" / "lanes" / "gh8.toml"
    if what == "gone":
        rec.symlink_to(rec.with_name("archived-meanwhile.toml"))
    else:
        rec.write_text('issue = "8"\nsupervisor = [' if what == "torn" else 'issue = "8"\n')
    err = s.run([SCRATCH, "run", "gate", "--", "true"]).err
    show(f"gh8.toml {what}; octo-feather-scratch run gate -- true:\n{err}")
    gone = SWEPT if what == "gone" else ()
    for session, root in roots.items():
        if session in gone:
            assert not root.exists(), f"{session}'s root {root} kept: {err}"
        else:
            assert (root / "notes.md").is_file(), f"{session}'s root {root} swept: {err}"
    if what != "gone":
        assert f"{rec}" in err, f"want gh8's unread record named: {err}"


def swept_damaged(s: Scratch, which: str) -> None:
    """world(s) with one hand-off log's line cut short (no JSON object): WHICH `open` (gh6's line
    naming OPEN), `director` (the director's naming DIRECTOR) or `archived` (gh5's, a line more)."""
    roots = world(s)
    top = s.root / "state" / "octo-feather"
    log = {
        "open": top / "lanes" / "gh6.handoffs.jsonl",
        "director": top / "director.handoffs.jsonl",
        "archived": top / "lanes" / "archive" / "gh5.handoffs.jsonl",
    }[which]
    if which == "archived":
        with log.open("a") as f:
            f.write(line("NOBODY", "w1:p11")[:-10] + "\n")
    else:
        log.write_text(log.read_text()[:-10] + "\n")
    err = s.run([SCRATCH, "run", "gate", "--", "true"]).err
    show(f"{log.name} damaged; octo-feather-scratch run gate -- true:\n{err}")
    gone = SWEPT if which == "archived" else ()
    for session, root in roots.items():
        if session in gone:
            assert not root.exists(), f"{session}'s root {root} kept: {err}"
        else:
            assert (root / "notes.md").is_file(), f"{session}'s root {root} swept: {err}"
    if which != "archived":
        assert f"a hand-off log unread ({log} line 1: " in err, f"want {log} named: {err}"
    listed = s.run([SCRATCH, "list"])
    show(f"octo-feather-scratch list:\n{listed.out}\n{listed.err}")
    assert f"unread: {log} line " in listed.out + listed.err, f"want {log} named unread: {listed}"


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
    main(
        parked_bounded,
        kept_whole,
        trim_unlogged,
        swept_on_run,
        swept_open_unread,
        swept_damaged,
        swept_blind,
        in_own_box,
    )
