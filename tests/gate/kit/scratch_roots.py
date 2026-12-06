"""The factory's scratch roots (#694, #1511, owner ruling 2026-12-06), through
scripts/octo-feather-scratch as a command, in a factory dir of the scenario's own
(OCTO_FEATHER_SCRATCH), so no sweep here reaches the box's other runs.

exits: a run exiting 0, red (3), by SIGTERM (to the run's process group, and to the command
alone) or by SIGINT leaves no root; its status is CMD's (128+N for signal N); CMD saw TMPDIR a
root in the factory dir.
killed: a run SIGKILLed with its process group leaves its root, which `list` shows stale (kind,
owner, age, size); while a process the run started still lives, the root is live and `sweep`
leaves it. A live run's root, and a 30-day-old dir named as a root but without the marker, stay
through `sweep`; the killed root is removed, its line naming it and its size; the next `run`
sweeps another killed root first, naming it.
kept: each of four runs keeps a dir as failure evidence (`keep`), each named with its size; the
newest three stay, kept, through `sweep`; the first is removed, named. `keep` prints the kept
path on stdout.
checkout: `checkout verify DIR` prints one root for DIR, the same on every call, another for
another DIR; `list` shows each, state checkout, owner its checkout; both stay through `sweep` and
a run's start while their DIRs exist; once one DIR is removed, `sweep` removes its root, naming
it, its size and its gone checkout, and leaves the other.
"""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
import time
from pathlib import Path

from testkit import ROOT, Scratch, main

CMD = str(ROOT / "scripts" / "octo-feather-scratch")


def world(s: Scratch) -> Path:
    f = s.root / "factory"
    s.env["OCTO_FEATHER_SCRATCH"] = str(f)
    s.env.pop("OCTO_FEATHER_SCRATCH_ROOT", None)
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


def sh(s: Scratch, body: str) -> list[str]:
    return ["sh", "-c", f'echo "$TMPDIR" > {s.root}/began; {body}']


def exits(s: Scratch) -> None:
    f = world(s)
    for body, want in (("exit 0", 0), ("touch $TMPDIR/x; exit 3", 3)):
        ran = s.run([CMD, "run", "gate", "--", *sh(s, body)], want=want)
        tmp = (s.root / "began").read_text().strip()
        assert tmp.startswith(f"{f}/gate."), f"TMPDIR {tmp}, want a root in {f}: {ran}"
        assert entries(f) == [], f"exit {want} left {entries(f)}"
    for sig, group in ((signal.SIGTERM, True), (signal.SIGTERM, False), (signal.SIGINT, True)):
        p = started(s, *sh(s, "sleep 60 & wait"))
        if group:
            os.killpg(p.pid, sig)
        else:
            p.send_signal(sig)
        p.wait(timeout=30)
        out = (s.root / "out").read_text()
        with contextlib.suppress(ProcessLookupError):  # the background sleep, which ignores SIGINT
            os.killpg(p.pid, signal.SIGKILL)
        how = f"{sig.name} to the {'group' if group else 'command'}"
        assert p.returncode == 128 + sig, f"{how}: exit {p.returncode}\n{out}"
        assert entries(f) == [], f"{how} left {entries(f)}\n{out}"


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
    ran = s.run([CMD, "run", "gate", "--", "true"])
    assert f"removed {dead2} (" in ran.err, f"want the next run to sweep {dead2}: {ran.err}"
    assert Path(mine).name in entries(f), "the next run removed a live root"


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
    rows = s.run([CMD, "list"]).out.splitlines()[1:]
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
    assert ra.startswith(f"{f}/verify."), ra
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


if __name__ == "__main__":
    main(exits, killed, kept, checkout)
