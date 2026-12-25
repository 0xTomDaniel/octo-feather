"""scripts/octo-feather-scratch as a command (its rules: its --help), in a factory dir of the
scenario's own (OCTO_FEATHER_SCRATCH), so no sweep here reaches the box's other runs (#1511).

exits: runs ending 0, 3, by SIGTERM (to the group, to the command alone) and by SIGINT; a
background sleep still in the root at the end leaves it, named, until a sweep after it ended.
killed: a run killed while its child lives, then with its group; a live run's root and an old
unmarked dir beside it; `list`, `sweep`, and the next `run`.
orphan (cwd, tmpdir): a root killed young; a run whose Python starts a process in its own session,
its cwd the root (code review on b02ac551) or only its TMPDIR there (#1513), outliving the run.
outlived (cwd, tmpdir): a run ending 0 while a process it started in its own session works in its
root (code review on 363a74af).
kept: four runs each keeping a dir.
checkout: `checkout verify DIR` for two dirs; `list`, `sweep`, a run's start, then one DIR removed
(#1515).
lanes: roots of two lanes of one Herdr session, one of a second session's lane of the same name
whose agent's pane id equals one of the first's, a gate run's kept root started in a lane's worker
dir, and one of each kind no log names: `list` totals each apart, largest first, and the box
(#1892).
short: in the default factory dir (no OCTO_FEATHER_SCRATCH: the box's own, as the factory runs),
a run, a run nested in it, an agent root (then closed), a kept root and a checkout's root (both
removed after): each root's path within the length budget, 24 bytes (octo-feather-scratch
--help, Length budget; CI run 47803289839).
"""

from __future__ import annotations

import contextlib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from testkit import ROOT, Scratch, main
from testkit.lane_scratch import MIB, agent_root

CMD = str(ROOT / "scripts" / "octo-feather-scratch")


MARKER = ".octo-feather-scratch.json"  # the marker (octo-feather-scratch --help, Files)
HOUR = 3600


def aged(root: str, seconds: float = HOUR) -> None:
    """ROOT's marker SECONDS old, as a run started that long ago leaves it."""
    then = time.time() - seconds
    os.utime(Path(root) / MARKER, (then, then))


def world(s: Scratch) -> Path:
    """S's factory dir, its runs inside the gate's own run (OCTO_FEATHER_SCRATCH_ROOT kept), as in
    a gate with a run scope: one admission per run tree, so none here admits or refuses on the box's
    memory (octo-feather-scratch --help, Memory admission; #1671)."""
    f = s.root / "factory"
    s.env["OCTO_FEATHER_SCRATCH"] = str(f)
    return f


def entries(f: Path) -> list[str]:
    return sorted(p.name for p in f.iterdir()) if f.exists() else []


def started(s: Scratch, *cmd: str) -> subprocess.Popen[str]:
    """`octo-feather-scratch run gate -- CMD` in a process group of its own, once CMD has begun
    (it writes s.root/began)."""
    began = s.root / "began"
    began.unlink(missing_ok=True)
    with (s.root / "out").open("w") as out:  # a file: a child outliving the run keeps no pipe open
        p = subprocess.Popen(
            [CMD, "run", "gate", "--", *cmd],
            env=s.env,
            stdout=out,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
        )
    for _ in range(200):
        if began.exists():
            return p
        time.sleep(0.05)
    p.kill()
    why = f"{cmd} never began: {(s.root / 'out').read_text()}"
    raise AssertionError(why)


def mark(s: Scratch) -> str:
    """Shell words writing TMPDIR to s.root/began whole (renamed into place): started() never
    reads it half written (#1711: an empty root read under load)."""
    return f'echo "$TMPDIR" > {s.root}/began.w && mv {s.root}/began.w {s.root}/began'


def sh(s: Scratch, body: str) -> list[str]:
    return ["sh", "-c", f"{mark(s)}; {body}"]


def exits(s: Scratch) -> None:
    f = world(s)
    for body, want in (("exit 0", 0), ("touch $TMPDIR/x; exit 3", 3)):
        ran = s.run([CMD, "run", "gate", "--", *sh(s, body)], want=want)
        tmp = (s.root / "began").read_text().strip()
        assert Path(tmp).parent == f, f"TMPDIR {tmp}, want a root in {f}: {ran}"
        assert entries(f) == [], f"exit {want} left {entries(f)}"
    # The background sleep outlives SIGTERM to the command alone, and ignores SIGINT: its root is
    # left, named in use, and swept once it ended. SIGTERM to the group ends it: the root goes.
    for sig, group, lives in (
        (signal.SIGTERM, True, False),
        (signal.SIGTERM, False, True),
        (signal.SIGINT, True, True),
    ):
        # began marked by the background job itself, so the sleep is started, ignoring SIGINT
        # (sh's background rule, kept through exec), before any signal lands (#1711: under load
        # the signal ended sh before it started the sleep, and the root rightly went)
        p = started(s, "sh", "-c", f"{{ {mark(s)}; exec sleep 60; }} & wait")
        root = (s.root / "began").read_text().strip()
        if group:
            os.killpg(p.pid, sig)
        else:
            p.send_signal(sig)
        p.wait(timeout=30)
        out = (s.root / "out").read_text()
        how = f"{sig.name} to the {'group' if group else 'command'}"
        assert p.returncode == 128 + sig, f"{how}: exit {p.returncode}\n{out}"
        if not lives:
            assert entries(f) == [], f"{how} left {entries(f)}\n{out}"
            continue
        assert entries(f) == [Path(root).name], f"{how}: want {root} left in use: {entries(f)}"
        assert f"{root} left: in use" in out, f"{how}: want the left root named\n{out}"
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, signal.SIGKILL)
        time.sleep(0.2)
        aged(root)
        ran = s.run([CMD, "sweep"])
        assert entries(f) == [], f"{how}: {root} kept by sweep once its sleep ended: {ran.err}"


def killed(s: Scratch) -> None:
    f = world(s)
    old = f / "gate.unmarked"
    old.mkdir(parents=True)
    (old / "data").write_text("not the factory's\n")
    month = time.time() - 30 * 86400
    os.utime(old / "data", (month, month))
    os.utime(old, (month, month))
    alive = started(s, *sh(s, "sleep 60"))  # a live run, started first: a run sweeps as it starts
    mine = (s.root / "began").read_text().strip()
    try:
        killed_beside(s, f, mine)
    finally:
        os.killpg(alive.pid, signal.SIGTERM)
        alive.wait()
    assert entries(f) == ["gate.unmarked"], entries(f)


def killed_beside(s: Scratch, f: Path, mine: str) -> None:
    # a killed run whose child still lives: live until it ends
    p = started(s, *sh(s, "sleep 60"))
    p.kill()  # the command alone: its sh and sleep live on
    p.wait()
    dead = (s.root / "began").read_text().strip()
    aged(dead)
    aged(mine)
    ran = s.run([CMD, "sweep"])
    assert dead in [str(f / e) for e in entries(f)], f"{dead} removed while its child lived: {ran}"
    os.killpg(p.pid, signal.SIGKILL)  # the rest of the run
    time.sleep(0.2)
    listed = s.run([CMD, "list"]).out
    line = next((ln for ln in listed.splitlines() if ln.endswith(dead)), "")
    assert line.split()[0] == "gate", f"want kind gate: {listed}"
    assert " stale " in line, f"want {dead} stale: {listed}"
    assert f"(pid {p.pid})" in line, f"want its owner's pid {p.pid}: {listed}"
    assert "gate.unmarked" not in listed, f"an unmarked dir listed: {listed}"
    listed = s.run([CMD, "list"]).out
    line = next((ln for ln in listed.splitlines() if ln.endswith(mine)), "")
    assert " live " in line, f"want {mine} live: {listed}"
    ran = s.run([CMD, "sweep"])
    said = [ln for ln in ran.err.splitlines() if "removed" in ln]
    assert len(said) == 1, f"want one removal named: {ran.err}"
    assert said[0].startswith(f"octo-feather-scratch: removed {dead} ("), said
    assert " KB, gate;" in said[0], f"want its size: {said}"
    left = entries(f)
    assert "gate.unmarked" in left, f"the unmarked dir removed: {left}"
    assert Path(mine).name in left, f"the live root removed: {left}"
    assert Path(dead).name not in left, f"the stale root left: {left}"
    # the next run sweeps a killed root before it starts
    k = started(s, *sh(s, "sleep 60"))
    dead2 = (s.root / "began").read_text().strip()
    os.killpg(k.pid, signal.SIGKILL)
    k.wait()
    aged(dead2)
    ran = s.run([CMD, "run", "gate", "--", "true"])
    assert f"removed {dead2} (" in ran.err, f"want the next run to sweep {dead2}: {ran.err}"
    assert Path(mine).name in entries(f), "the next run removed a live root"


ORPHAN = """import os, subprocess, sys
tmp = os.environ["TMPDIR"]
if sys.argv[3] == "cwd":  # its cwd the root, no TMPDIR
    env, cwd = {k: v for k, v in os.environ.items() if k != "TMPDIR"}, tmp
else:  # only its TMPDIR there, as a run between files (seen live: a verify root, #1513)
    env, cwd = dict(os.environ), "/"
p = subprocess.Popen(["sleep", "60"], cwd=cwd, env=env, start_new_session=True)
open(sys.argv[1], "w").write(str(p.pid))
open(sys.argv[2], "w").write(os.environ["TMPDIR"])
subprocess.run(["sleep", "60"])
"""


def orphan(s: Scratch, how: str) -> None:
    """HOW: cwd or tmpdir, what the outliving process has in the root."""
    f = world(s)
    # a run killed young: left, whatever its lock
    k = started(s, *sh(s, "sleep 60"))
    young = (s.root / "began").read_text().strip()
    os.killpg(k.pid, signal.SIGKILL)
    k.wait()
    ran = s.run([CMD, "sweep"])
    assert Path(young).name in entries(f), f"a root killed young swept: {ran}"
    # a run whose Python started a process of its own (subprocess closes inherited fds), in a
    # session of its own, its cwd the root and no TMPDIR: the run killed, that process lives
    pidf, began = s.root / "orphan.pid", s.root / "began"
    began.unlink(missing_ok=True)
    with (s.root / "out").open("w") as out:
        p = subprocess.Popen(
            [CMD, "run", "gate", "--", sys.executable, "-c", ORPHAN, str(pidf), str(began), how],
            env=s.env,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    for _ in range(200):
        if began.exists() and began.read_text():
            break
        time.sleep(0.05)
    used = began.read_text().strip()
    holder = int(pidf.read_text())
    os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    aged(used)
    aged(young)
    try:
        listed = s.run([CMD, "list"]).out
        line = next((ln for ln in listed.splitlines() if ln.endswith(used)), "")
        assert " live " in line, f"want {used} live while pid {holder} works in it: {listed}"
        ran = s.run([CMD, "sweep"])
        assert Path(used).name in entries(f), f"swept while pid {holder} works in it: {ran}"
        assert f"removed {young} (" in ran.err, f"want the aged stale root swept: {ran.err}"
    finally:
        os.kill(holder, signal.SIGKILL)
    for _ in range(50):  # the holder reaped by init
        if not Path(f"/proc/{holder}").exists():
            break
        time.sleep(0.1)
    ran = s.run([CMD, "sweep"])
    assert f"removed {used} (" in ran.err, f"want it swept once its holder ended: {ran.err}"


# ORPHAN's process, its output away from the run's (the caller reads that to its end), then exit 0
OUTLIVE = ORPHAN.removesuffix('subprocess.run(["sleep", "60"])\n').replace(
    "start_new_session=True)", "start_new_session=True, stdout=-3, stderr=-3)"
)


def outlived(s: Scratch, how: str) -> None:
    """HOW: cwd or tmpdir. A run whose command starts a process in its own session (no lock
    inherited), its cwd or TMPDIR in the root, then exits 0: the run's end leaves the root, named
    in use; once that process ended, sweep removes it (code review on 363a74af)."""
    f = world(s)
    pidf, began = s.root / "outlived.pid", s.root / "began"
    cmd = [sys.executable, "-c", OUTLIVE, str(pidf), str(began), how]
    ran = s.run([CMD, "run", "gate", "--", *cmd])
    used, holder = began.read_text().strip(), int(pidf.read_text())
    try:
        assert Path(used).name in entries(f), f"{used} removed at the run's end, pid {holder} in it"
        assert f"{used} left: in use" in ran.err, f"want the left root named: {ran.err}"
        assert f"pid {holder}" in ran.err, f"want its user named: {ran.err}"
    finally:
        os.kill(holder, signal.SIGKILL)
    for _ in range(50):  # the holder reaped by init
        if not Path(f"/proc/{holder}").exists():
            break
        time.sleep(0.1)
    aged(used)
    ran = s.run([CMD, "sweep"])
    assert f"removed {used} (" in ran.err, f"want it swept once its user ended: {ran.err}"


def kept(s: Scratch) -> None:
    f = world(s)
    named: list[Path] = []
    last = ""
    for i in range(4):
        ev = f"$TMPDIR/ev{i}"
        body = f"mkdir {ev} && echo {i} > {ev}/log && {CMD} keep {ev}; exit 1"
        ran = s.run([CMD, "run", "gate", "--", *sh(s, body)], want=1)
        last = ran.err
        said = [ln for ln in last.splitlines() if "kept as failure evidence" in ln]
        assert len(said) == 1, last
        assert f"/ev{i} (" in said[0], said
        assert "KB)" in said[0], f"want its size: {said}"
        named.append(Path(said[0].split("evidence: ")[1].split(" (")[0]))
        assert ran.out.splitlines() == [str(named[-1])], f"want its kept path on stdout: {ran}"
        time.sleep(0.05)
    first = named[0].parent
    assert f"removed {first} (" in last, f"want the oldest kept named as removed: {last}"
    rows = s.run([CMD, "list"]).out.split("\n\n")[0].splitlines()[1:]  # its roots' rows
    assert len(rows) == 3, rows
    assert all(" kept " in r for r in rows), rows
    assert not first.exists(), f"the oldest kept {first} over the bound stayed"
    for n in named[1:]:
        assert n.exists(), f"{n} removed within the bound"
    s.run([CMD, "sweep"])
    assert len(entries(f)) == 3, entries(f)


def checkout(s: Scratch) -> None:
    f = world(s)
    a, b = s.root / "wt-a", s.root / "wt-b"
    a.mkdir()
    b.mkdir()
    ra = s.run([CMD, "checkout", "verify", str(a)]).out
    assert Path(ra).parent == f, ra
    assert s.run([CMD, "checkout", "verify", str(a)]).out == ra, "a second call made another root"
    rb = s.run([CMD, "checkout", "verify", str(b)]).out
    assert rb != ra, "two checkouts share one root"
    (Path(ra) / "evidence").mkdir()
    (Path(ra) / "evidence" / "summary.txt").write_text("PASS\n")
    listed = s.run([CMD, "list"]).out
    for r, d in ((ra, a), (rb, b)):
        line = next((ln for ln in listed.splitlines() if ln.endswith(r)), "")
        assert " checkout " in line, f"want {r} state checkout: {listed}"
        assert f"checkout {d}" in line, f"want its owner the checkout {d}: {listed}"
    s.run([CMD, "sweep"])
    s.run([CMD, "run", "gate", "--", "true"])
    assert entries(f) == sorted([Path(ra).name, Path(rb).name]), entries(f)
    a.rmdir()
    ran = s.run([CMD, "sweep"])
    said = [ln for ln in ran.err.splitlines() if "removed" in ln]
    assert len(said) == 1, f"want one removal named: {ran.err}"
    assert said[0].startswith(f"octo-feather-scratch: removed {ra} ("), said
    assert " KB, verify; its checkout " in said[0], f"want its size, kind and why: {said}"
    assert f"{a} is gone" in said[0], said
    assert entries(f) == [Path(rb).name], entries(f)


ROOT_MAX = 24  # bytes: a root's path at most (octo-feather-scratch --help, Length budget)


def short(s: Scratch) -> None:
    for k in ("OCTO_FEATHER_SCRATCH", "OCTO_FEATHER_SCRATCH_KIND"):  # the gate's run kept (world)
        s.env.pop(k, None)
    asked = subprocess.run([CMD, "need", "gate"], env=s.env, capture_output=True, check=False)
    default = f"/tmp/of-{os.getuid()}"  # noqa: S108  the default factory dir (--help, Files)
    assert f" on the filesystem holding {default}\n".encode() in asked.stdout, (
        f"want {default}: {asked}"
    )
    # every root in a factory dir of the scenario's own as long as the longest default the budget
    # covers (/tmp/of-UID, a 7-digit UID: 15 bytes), never the box's (#1602)
    f = Path(tempfile.mkdtemp(prefix="of", dir="/tmp"))  # /tmp/ofXXXXXXXX
    assert len(str(f)) == len("/tmp/of-1234567"), f  # noqa: S108
    s.env["OCTO_FEATHER_SCRATCH"] = str(f)
    try:
        inner = f'{CMD} run gate -- sh -c "echo \\$TMPDIR > {s.root}/inner"'
        s.run([CMD, "run", "gate", "--", *sh(s, inner)])
        session = f"short-{os.getpid()}"
        agent = s.run([CMD, "agent", session]).out
        s.run([CMD, "close", session])
        # a kept root and a checkout's, of a kind of this test's own (kept roots are bounded per
        # kind): they outlive their run by design, removed with the factory dir below
        keep = f'mkdir "$TMPDIR/ev" && {CMD} keep "$TMPDIR/ev"'
        out = s.run([CMD, "run", "short-test", "--", "sh", "-c", keep]).out
        (s.root / "co").mkdir()
        roots = {
            "run": (s.root / "began").read_text().strip(),
            "nested run": (s.root / "inner").read_text().strip(),
            "agent": agent,
            "kept": str(Path(out.splitlines()[-1]).parent),
            "checkout": s.run([CMD, "checkout", "short-test", str(s.root / "co")]).out,
        }
        for what, root in roots.items():
            n = len(root.encode())
            assert n <= ROOT_MAX, f"{what} root {root}: {n} bytes, over the budget of {ROOT_MAX}"
            assert Path(root).parent == f, f"{what} root {root}: not in {f}"
    finally:
        shutil.rmtree(f, ignore_errors=True)


def lanes(s: Scratch) -> None:
    """comms#acceptance-scratch-by-lane, #session-state: in the default Herdr session lane gh1's
    workers a1 (parked, 4 MiB) and a2 (1 MiB) and lane gh2's parked b1 (1 MiB); in session other a
    lane gh1 too, its parked c1 (3 MiB) on pane w1:p2 as a1; a gate run's kept root started under
    b1's dir; an agent root and a gate run's kept root no hand-off log names. `list`: its rows as
    before, then one line per session and lane, largest first, the unattributed apart, and the box's
    total, how much of it parked agents', and the filesystem holding the factory dir."""
    f = world(s)
    s.env["XDG_STATE_HOME"] = str(s.root / "xdg")
    top = s.root / "xdg" / "octo-feather"
    gh1, gh2 = top / "lanes" / "gh1.handoffs.jsonl", top / "lanes" / "gh2.handoffs.jsonl"
    agent_root(s, gh1, "a1", "w1:p2", 4)
    agent_root(s, gh1, "a2", "w1:p3", 1, parked=False)
    agent_root(s, gh2, "b1", "w2:p2", 1)
    agent_root(s, top / "sessions" / "other" / "lanes" / "gh1.handoffs.jsonl", "c1", "w1:p2", 3)
    nobody = Path(s.run([CMD, "agent", "zz", "--pane", "w9:p9"]).out)
    (nobody / "copy").write_bytes(b"\1" * MIB)
    keep = f"mkdir $TMPDIR/ev && echo x > $TMPDIR/ev/log && {CMD} keep $TMPDIR/ev; exit 1"
    for cwd in (s.root / "wt-b1" / "sub", s.root):
        cwd.mkdir(parents=True, exist_ok=True)
        s.run([CMD, "run", "gate", "--", *sh(s, keep)], want=1, cwd=cwd)
    listed = s.run([CMD, "list"]).out
    sys.stdout.write(f"$ octo-feather-scratch list\n{listed}\n")
    rows, _, totals = listed.partition("\n\n")
    assert [r.split()[-1].rsplit("/", 1)[0] for r in rows.splitlines()[1:]] == [str(f)] * 7, listed
    got = [re.split(r" {2,}", ln) for ln in totals.splitlines()]
    assert got[:5] == [
        ["SESSION", "LANE", "ROOTS", "SIZE", "PARKED"],
        ["default", "gh1", "2", "5.0 MB", "4.0 MB"],
        ["other", "gh1", "1", "3.0 MB", "3.0 MB"],
        ["default", "gh2", "2", "1.0 MB", "1.0 MB"],
        ["-", "(unattributed)", "2", "1.0 MB", "0 B"],
    ], listed
    box = rf"box: 7 roots, 10\.\d MB, 8\.0 MB of it parked agents'; factory dir {re.escape(str(f))}"
    assert re.fullmatch(rf"{box} on \S+ \((disk|memory)\)", totals.splitlines()[5]), listed
    assert len(got) == 6, listed  # the head, four lines, the box's


if __name__ == "__main__":
    main(exits, killed, orphan, outlived, kept, checkout, short, lanes)
