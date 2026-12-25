"""Memory admission (#1621; the rule: scripts/octo-feather-scratch --help, Memory admission), end
to end through the command and herdr-spawn, each from a kit copy whose gate-budget.toml seeds small
needs, a short wait and start window, with the scenario's own factory dir and state dir (its own
peaks file; a director.toml only where a scenario writes one, its director a testkit Herdr agent),
so nothing here tells the real director or reckons by the box's own seeds. Each start under test
runs in a plain scope of the box's real systemd user manager (octo-feather-test-<hex>.scope,
stopped on leaving), so it is inside no run, the gate's own included. Over-need is reached through
the need the command reads, a recorded memory peak no box holds, never by allocating; the available
memory is the box's own MemAvailable, but in reckoned, where the kernel is stood in.

reckoned: the kernel stood in (a user and mount namespace, unshare -Urm, binding a MemAvailable of
1200 MiB over /proc/meminfo and a cgroup tree over /sys/fs/cgroup: a hold run's scope at 100 MiB,
an implementer's agent scope at 50 MiB with role, name and start time written, another cgroup at
1 GiB), the hold run's and the implementer's recorded peaks 400 MiB (each need 500.0 MB):
`need --role implementer` while the agent starts prints 1.2 GB - 850.0 MB reserved by 2 kit
scopes (450.0 MB the agent's, 400.0 MB the run's) = 350.0 MB available, short 150.0 MB, exit 75,
though MemAvailable alone covers the need; its start window past, 1.2 GB - 400.0 MB = 800.0 MB,
admitted, exit 0; the hold run's recorded peak then 1600 MiB (its need 2000 MiB, 1900 MiB reserved
over the 1200 MiB), the available memory prints signed in its unit: 1.2 GB - 1.9 GB = -700.0 MB,
exit 75.

demo: with a hold run live (its recorded memory peak 400 MiB: need 500.0 MB), an implementer
spawned by herdr-spawn into its own real scope (an implementer's 400 MiB peak recorded) and a scope
with no role written (as adopted before #1621), `need --role implementer` prints the implementer's
need, the reckoning (octo-feather-scratch --help, Memory admission) naming the hold run's
reservation and the new agent's, then, its 15 s start window past, the agent named past it and
the unlabelled scope named with no role written; and a spawn would start now (exit 0). With an
implementer's peak no box holds recorded, the same exits 75, short: a spawn would wait up to 2 s,
then refuse, and the holders name the hold run.
refused: a run of a kind of its own whose recorded memory peak no box holds waits, then is refused
after the 2 s bound, exit 75, its command never run, naming its need and its source line, the
available memory and its reckoning, and the holders; the scenario's director (its director.toml
`pane`, an idle agent of the testkit Herdr) receives one notice per cause through the kit's own
herdr-say (#1796): MemAvailable under the need, then the refusal; its state dir's
scratch-memory.log holds the wait's start (not told), the two notices (told), then the wait's end
(refused); a small run is admitted at once: no notice, no log line.
nested: such a run (its own kind) inside an outer run starts, named, no admission of its own.
hand_made (#1714): with OCTO_FEATHER_SCRATCH_ROOT a hand-made dir (no run's marker, no live run),
outside every run, a run is no nested run: named on stderr, it gets a run scope of its own
(octo-feather-run-KIND-<hex>.scope) and takes its own admission, so one whose recorded memory peak
no box holds waits, then is refused, exit 75, its command never run.
spawn_refused: herdr-spawn of an implementer whose recorded peak no box holds, outside any run,
waits 1 s, then is refused: herdr-spawn exits 75 naming the refusal, its tab closed, no agent
started, its scratch root gone.
covered (#1707): inside an outer run of its own, a process of that run's tree starts a hold run
in a plain scope (inside no run by env or cgroup: it takes its own admission and gets its own run
scope): `memory` from inside the outer run's tree names the hold run's reservation; `memory` from
outside every run (a transient service of the user manager, OCTO_FEATHER_SCRATCH unset) does not.
elsewhere (#1707): a run started outside every run (a transient service) under a factory dir of its
own (OCTO_FEATHER_SCRATCH, the scenario's) is named with its reservation by `memory` from outside
every run with the default factory dir, and from this scenario's own process.

raced (#1796): over a stood-in kernel (a MemAvailable of 800 MiB and an empty cgroup tree, as
reckoned binds them; the testkit's systemd stand-in on PATH, so each run is unscoped: no scope
ever reserves), two `run gate-fast` (need 500.0 MB each) started at once from plain scopes: one
runs, the other waits (its stderr says so; `memory` reckons the first's 500.0 MB reserved from
its admission, with no scope, and lists the wait), and it starts only once the first, held on a
fifo, is let go; the director is told nothing; the log holds the wait's start (not told) and end.
ordered (#1796): over the same kernel, a hold run (need 500.0 MB) holds; a big run (need 600.0
MB) arrives and waits; a small one (need 250.0 MB, which fits beside the hold) arrives after and
waits too, the big one's need held; the hold let go, the big one starts first, the small one
only once the big one ends; no notice. Then, its wait bound 2 s: the big one waits behind the
hold past its bound and is not refused (it would fit once the hold ends): the director is told
once, that it waits past the bound; the hold let go, it starts.
backfilled (#1814; the rule: octo-feather-scratch --help, Memory admission): over the same
kernel, a hold run (need 500.0 MB) holds and a big run (need 600.0 MB) waits; `need --role
implementer` (need 100.0 MB) names the big run waiting ahead and that a spawn would start now by
backfill (exit 0); small runs (need 100.0 MB each) arriving after it: the first two start at once,
`memory` naming them backfilled past it; the third waits; the hold let go, the big one starts with
the two small ones still running, the third only once a small one ends; no notice.
released (#1814 review): over the same kernel, two hold runs (need 300.0 and 200.0 MB) hold and a
big run (need 600.0 MB) waits; a small run (need 100.0 MB) arriving after it waits: once the
300 MB hold alone ends the big one starts; the small one only once the big one ends.
starved (#1814 review): over the same kernel, a hold run (need 500.0 MB) holds, a big run (need
600.0 MB) and a huge one (need 750.0 MB) wait in that order; a small run (need 100.0 MB) arriving
after them waits: the hold let go, the big one starts; the big one let go, the huge one; the small
one only once the huge one ends.
beside (#1815): over the same kernel, gate-fast lines of 6 items (memory peak 80 MiB) and 300 items
(480 MiB): a large fast run (300 items, need 600.0 MB) holds; `need gate-fast`, the kind's worst
case (600.0 MB), would wait (exit 75); a small fast run (6 items, need 100.0 MB by its bucket)
starts beside it at once, named with its selection and need; no notice.
handed (#1796 review): over the same kernel, an implementer spawn admitted through `agent --role`
(need 500.0 MB) reserves its need in `need --role implementer` (exit 75); its pane's agent scope
made, no role written yet (the window before adopt writes it), the spawn still reserves it, the
scope named as reserving nothing; its role and start time written, the scope reserves 490.0 MB
(its need less its 10 MiB memory.current) and the spawn's own line is gone.
noticed (#1796 review): over the same kernel, two runs of one lane, each need 1000 MiB over the
MemAvailable of 800 MiB, start at once; the director's herdr-say (the kit's) held on a fifo until
both waits have begun: the director is told once of the shortage, the other start logging it not
told, its lane told of that cause already.
noticed_scratch (#1892, comms#acceptance-report-scratch): over the same kernel, a run of need 1000
MiB waits: with a factory dir holding no root its notice ends as before (`largest holders: no kit
scope`); with the factory dir under /dev/shm (a tmpfs) holding lane gh1's and gh2's parked workers'
roots and one no log names, the notice ends with the scratch held in memory and its largest
holders by lane; `memory` lists that wait while open, and once SIGTERM ends it, none, its end
logged.
Each start's CMD says `started` and blocks reading a fifo of its own the test writes to let it
end: the test reads each start's output as it comes (select, no clock), never sleeps.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import TYPE_CHECKING, cast

from agent_scope import probe, scope_of, show, stop
from lane_stale import Factory
from run_scope import memory_line
from run_scope import world as scratch_world
from scratch_need import MEMORY_BUDGET, agent_line, memory_kit
from scratch_need import world as need_world
from testkit import ROOT, Scratch, main
from testkit.lane_scratch import agent_root

if TYPE_CHECKING:
    from collections.abc import Callable

HUGE = 1 << 50  # bytes: a memory peak no box holds
MIB = 1 << 20
SAY = ROOT / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say"
HEAD = re.compile(
    r"available: (-?[0-9.]+) ([KMG]?B) = MemAvailable \(/proc/meminfo\) ([0-9.]+) ([KMG]?B) -"
    r" ([0-9.]+) ([KMG]?B) reserved by \d+ kit scopes? starting or running \(each max\(0, its need"
    r" - its memory\.current\)\):?"
)
WINDOW = 15  # the demo's start window, seconds


def memory_lines(s: Scratch) -> list[str]:
    """The scratch log's memory lines (waits and notices), its removal lines aside
    (octo-feather-scratch --help, Removal log)."""
    log = (state(s) / "scratch-memory.log").read_text().splitlines()
    return [x for x in log if " memory: " in x]


def scoped(unit: str, *cmd: str) -> list[str]:
    """CMD run in plain scope UNIT of the box's user manager (the real systemd-run, whatever
    stand-in the scenario put on PATH): inside no run."""
    run = shutil.which("systemd-run", path="/usr/bin:/bin") or "systemd-run"
    return [run, "--user", "--scope", "--quiet", "--collect", "--unit", unit, *cmd]


def test_unit() -> str:
    return f"octo-feather-test-{secrets.token_hex(4)}.scope"


def state(s: Scratch) -> Path:
    """The scenario's state dir (scratch_need.py world)."""
    d = s.root / "state" / "octo-feather"
    d.mkdir(parents=True, exist_ok=True)
    return d


def over() -> str:
    """A run kind of this scenario's own, so its need no box holds is never another scenario's
    live run's (each scenario reckons every live run scope by its own state dir)."""
    return f"over-{secrets.token_hex(3)}"


def small(f: Factory, wait: int, window: int) -> str:
    """F's kit copy's gate-budget.toml with small memory needs (2 MiB each), WAIT and WINDOW; its
    command's path."""
    budget = f.kit / "gate-budget.toml"
    text = budget.read_text()
    for key, v in (("memory_wait_seconds", wait), ("agent_start_seconds", window)):
        assert re.search(rf"^{key} = \d+$", text, re.MULTILINE), f"no {key}"
        text = re.sub(rf"^{key} = \d+$", f"{key} = {v}", text, flags=re.MULTILINE)
    text = re.sub(r"^([\w-]+) = \d{7,}$", r"\1 = 2097152", text, flags=re.MULTILINE)
    budget.write_text(text)
    return str(f.kit / "scripts" / "octo-feather-scratch")


def demo(s: Scratch) -> None:
    f = Factory(s)
    cmd = small(f, 2, WINDOW)
    for name in ("busctl", "systemctl"):  # the box's real manager: a real agent scope
        (s.bin / name).unlink(missing_ok=True)
    memory_line(
        s, "hold", 400 << 20, Path(s.run([str(f.kit / "scripts" / "octo-feather-state")]).out)
    )
    agent_line(s, cmd, "implementer", "w1:p8", 400 << 20)
    unit, where = test_unit(), s.root / "hold-cg"
    hold = f'cut -d: -f3 /proc/self/cgroup > "{where}.tmp"; mv "{where}.tmp" "{where}"; sleep 120'
    holder = subprocess.Popen(scoped(unit, cmd, "run", "hold", "--", "sh", "-c", hold), env=s.env)
    run_cg = agent_cg = ""
    try:
        for _ in range(400):
            if where.is_file():
                break
            time.sleep(0.05)
        run_cg = where.read_text().strip()
        run_unit = run_cg.rsplit("/", 1)[-1]
        assert re.fullmatch(r"octo-feather-run-hold-[0-9a-f]{8}\.scope", run_unit), run_cg
        pane = f.launch("implementer-a")
        agent_cg = scope_of(int(cast("int", f.agents()[pane]["shell_pid"])))
        assert f"/octo-feather-agent-{pane}-" in agent_cg, agent_cg
        with probe(s, "octo-feather-agent-w1:p7-") as (old, _, _):
            ran = s.run([cmd, "need", "--role", "implementer"])
            show(f"$ octo-feather-scratch need --role implementer (agent just spawned)\n{ran.out}")
            lines = ran.out.splitlines()
            assert lines[0].startswith("memory: 500.0 MB for role implementer (memory peak"), (
                ran.out
            )
            assert HEAD.fullmatch(lines[1]), ran.out
            assert re.search(
                r"^ +4\d\d\.\d MB  run hold: need 500\.0 MB, memory\.current [0-9.]+ [KM]?B; run:"
                rf" reserves for its life; {re.escape(run_unit)}$",
                ran.out,
                re.MULTILINE,
            ), f"want the hold run's reservation:\n{ran.out}"
            assert re.search(
                rf"^ +[0-9.]+ [KM]?B  agent {re.escape(pane)} implementer-a \(implementer\): need"
                rf" 500\.0 MB, memory\.current [0-9.]+ [KM]?B; starting: \d+ s of its {WINDOW} s"
                " start window; octo-feather-agent-",
                ran.out,
                re.MULTILINE,
            ), f"want the starting agent's reservation:\n{ran.out}"
            pane_old = old.removeprefix("octo-feather-agent-").rsplit("-", 1)[0]
            assert re.search(
                r"^  reserve nothing, no role written \(adopted before #1621\): agent"
                rf" .*\b{re.escape(pane_old)}\b",
                ran.out,
                re.MULTILINE,
            ), ran.out
            assert lines[-1] == (
                "admitted: the available memory covers the need; a spawn of role implementer"
                " would start now"
            ), ran.out
            time.sleep(WINDOW + 1)
            later = s.run([cmd, "need", "--role", "implementer"]).out
            show(f"$ octo-feather-scratch need --role implementer ({WINDOW} s on)\n{later}")
            assert re.search(
                rf"^  reserve nothing, past its {WINDOW} s start window: agent"
                rf" .*\b{re.escape(pane)}\b",
                later,
                re.MULTILINE,
            ), later
        agent_line(s, cmd, "implementer", "w1:p9", HUGE)
        short = s.run([cmd, "need", "--role", "implementer"], want=75).out
        show(f"$ octo-feather-scratch need --role implementer (a peak no box holds)\n{short}")
        assert re.search(
            r"^short: [0-9.]+ GB more available memory needed; a spawn of role implementer would"
            r" wait up to 2 s \(gate-budget\.toml memory_wait_seconds\), then refuse$",
            short,
            re.MULTILINE,
        ), short
        holders = short.split("holders, the kit's scopes by memory.current:\n", 1)[-1]
        assert re.search(
            rf"^ +[0-9.]+ [KM]?B  run hold; run: reserves for its life  \S+/{re.escape(run_unit)}$",
            holders,
            re.MULTILINE,
        ), short
        assert "the largest other cgroups by memory.current (of /sys/fs/cgroup):" in short, short
    finally:
        holder.kill()
        stop(f"/{unit}", run_cg, agent_cg)
        f.close()


def refused(s: Scratch) -> None:
    cmd = scratch_world(s)
    told = director(s)
    kind = over()
    memory_line(s, kind, HUGE)
    unit = test_unit()
    began = time.monotonic()
    try:
        ran = s.run(scoped(unit, cmd, "run", kind, "--", "touch", str(s.root / "ran")), want=75)
    finally:
        stop(f"/{unit}")
    took = time.monotonic() - began
    show(f"$ octo-feather-scratch run {kind} -- touch ran: exit 75 after {took:.1f} s\n{ran.err}")
    assert 2 <= took < 30, took
    assert not (s.root / "ran").exists(), "refused, yet its command ran"
    err = ran.err
    assert re.search(
        rf"a {kind} run in \S+ \(pid \d+\): waits for memory in arrival order \(gate-budget\.toml"
        r" memory_wait_seconds 2 s: ",
        err,
    ), err
    assert "refused after 2 s: its memory need exceeds the available memory; not started" in err
    assert re.search(
        rf"^memory: [0-9.]+ GB for a {kind} run in .+ \(memory peak [0-9.]+ GB \+ 25% margin; the"
        rf" largest of 1 {kind} run with a memory peak in the last 7 days: .*; line 1 of \S+\)$",
        err,
        re.MULTILINE,
    ), err
    assert any(HEAD.fullmatch(x) for x in err.splitlines()), err
    assert re.search(r"^short: [0-9.]+ GB more available memory needed$", err, re.MULTILINE), err
    assert "the largest other cgroups by memory.current (of /sys/fs/cgroup):" in err, err
    calls = told()
    lane = re.escape(str(s.root))
    assert len(calls) == 2, calls  # its two causes: the shortage, the refusal
    assert re.match(
        rf"octo-feather-scratch: lane {lane}, MemAvailable under the need: a {kind} run in \S+"
        r" \(pid \d+\) waits for memory: MemAvailable is under its need: need [0-9.]+ GB"
        r" \(memory peak .*\); available",
        calls[0],
    ), calls
    assert re.match(
        rf"octo-feather-scratch: lane {lane}, refused: a {kind} run in \S+ \(pid \d+\) refused"
        r" after 2 s: could not fit once earlier holders end: need [0-9.]+ GB",
        calls[1],
    ), calls
    log = memory_lines(s)
    assert len(log) == 4, log  # the wait's start, its two notices, its end
    assert re.fullmatch(
        rf"\S+Z memory: octo-feather-scratch: a {kind} run in .+ \(pid \d+\) waits for memory, in"
        r" arrival order: need .+ \(not told: its cause, MemAvailable under the need, told next\)",
        log[0],
    ), log
    assert [x.endswith("(told w1:p9)") for x in log[1:3]] == [True, True], log
    assert re.fullmatch(
        rf"\S+Z memory: octo-feather-scratch: a {kind} run in .+ \(pid \d+\) ended its wait:"
        r" refused after [2-9]s",
        log[3],
    ), log

    unit = test_unit()
    try:
        ok = s.run(scoped(unit, cmd, "run", "small", "--", "touch", str(s.root / "ok")))
    finally:
        stop(f"/{unit}")
    assert (s.root / "ok").exists(), "a small run, admitted at once, never ran"
    assert "waits for memory" not in ok.err, ok.err
    assert len(told()) == 2, "the director told of a start admitted at once"
    assert len(memory_lines(s)) == 4
    show(f"director w1:p9 received: {calls[0]}\nlogged: {log[0]}")


def reckoned(s: Scratch) -> None:
    need_world(s)
    cmd = memory_kit(s)
    memory_line(s, "hold", 400 * MIB)
    agent_line(s, cmd, "implementer", "w1:p8", 400 * MIB)
    pre = kernel(s, 1200)
    k = s.root / "kernel"
    run = k / "cgroup" / "user.slice" / "octo-feather-run-hold-0123abcd.scope"
    agent = k / "cgroup" / "user.slice" / "octo-feather-agent-w1:p7-89abcdef.scope"
    other = k / "cgroup" / "user.slice" / "session-1.scope"
    for d, current in ((run, 100 * MIB), (agent, 50 * MIB), (other, 1024 * MIB)):
        d.mkdir(parents=True)
        (d / "memory.current").write_text(f"{current}\n")
    for attr, v in (("role", "implementer"), ("name", "implementer-a")):
        os.setxattr(agent, f"user.octo-feather.{attr}", v.encode())
    need = [*pre, cmd, "need", "--role", "implementer"]
    reckoning = (
        "available: {} = MemAvailable (/proc/meminfo) 1.2 GB - {} reserved by {} starting or"
        " running (each max(0, its need - its memory.current)):"
    )
    run_line = (
        "   400.0 MB  run hold: need 500.0 MB, memory.current 100.0 MB; run: reserves for its life;"
        " octo-feather-run-hold-0123abcd.scope"
    )

    os.setxattr(agent, "user.octo-feather.started", str(int(time.time())).encode())
    short = s.run(need, want=75).out
    show(f"$ octo-feather-scratch need --role implementer (agent starting)\n{short}")
    lines = short.splitlines()
    assert lines[0].startswith("memory: 500.0 MB for role implementer (memory peak 400.0 MB"), short
    assert lines[1] == reckoning.format("350.0 MB", "850.0 MB", "2 kit scopes"), short
    assert re.fullmatch(
        r"   450\.0 MB  agent w1:p7 implementer-a \(implementer\): need 500\.0 MB, memory\.current"
        r" 50\.0 MB; starting: [0-9] s of its 30 s start window;"
        r" octo-feather-agent-w1:p7-89abcdef\.scope",
        lines[2],
    ), short
    assert lines[3] == run_line, short
    assert lines[4] == (
        "short: 150.0 MB more available memory needed; a spawn of role implementer would wait in"
        " arrival order (gate-budget.toml memory_wait_seconds 2 s: past it, the director told, on:"
        " it could fit once earlier holders end)"
    ), short
    assert lines[-1] == "     1.0 GB  /user.slice/session-1.scope", short

    os.setxattr(agent, "user.octo-feather.started", str(int(time.time()) - 3600).encode())
    ok = s.run(need).out
    show(f"$ octo-feather-scratch need --role implementer (its start window past)\n{ok}")
    assert ok.splitlines()[1:] == [
        reckoning.format("800.0 MB", "400.0 MB", "1 kit scope"),
        run_line,
        "  reserve nothing, past its 30 s start window: agent w1:p7 implementer-a",
        (
            "admitted: the available memory covers the need; a spawn of role implementer would"
            " start now"
        ),
    ], ok

    memory_line(s, "hold", 1600 * MIB)  # its need 2000 MiB: 1900 MiB reserved, over MemAvailable
    under = s.run(need, want=75).out
    show(f"$ octo-feather-scratch need --role implementer (reserved over MemAvailable)\n{under}")
    assert under.splitlines()[1] == reckoning.format("-700.0 MB", "1.9 GB", "1 kit scope"), under


def nested(s: Scratch) -> None:
    cmd = scratch_world(s)
    kind = over()
    memory_line(s, kind, HUGE)
    unit = test_unit()
    inner = [cmd, "run", kind, "--", "touch", str(s.root / "ran")]
    try:
        ran = s.run(scoped(unit, cmd, "run", "outer", "--", *inner))
    finally:
        stop(f"/{unit}")
    assert (s.root / "ran").exists(), f"the run inside a run never ran: {ran.err}"
    assert f"run {kind}: inside the run of root " in ran.err, ran.err
    assert "no memory admission of its own (the outer run's)" in ran.err, ran.err
    assert "waits for memory" not in ran.err, ran.err
    show(f"nested: {ran.err}")


def hand_made(s: Scratch) -> None:
    cmd = scratch_world(s)
    hand = s.root / "hand-made"
    hand.mkdir()
    s.env["OCTO_FEATHER_SCRATCH_ROOT"] = str(hand)
    why = f"OCTO_FEATHER_SCRATCH_ROOT {hand} is not the root of a live run: no run's marker in it"
    small_kind, where = over(), s.root / "run-cg"
    unit = test_unit()
    try:
        ran = s.run(scoped(unit, cmd, "run", small_kind, "--", "sh", "-c", written(where)))
    finally:
        stop(f"/{unit}")
    show(f"$ octo-feather-scratch run {small_kind} (a hand-made root)\n{ran.err}")
    assert why in ran.err, ran.err
    run_unit = cg_file(where).rsplit("/", 1)[-1]
    assert re.fullmatch(rf"octo-feather-run-{small_kind}-[0-9a-f]{{8}}\.scope", run_unit), run_unit
    assert f"run {small_kind}: admitted, in run scope {run_unit}" in ran.err, ran.err
    kind = over()
    memory_line(s, kind, HUGE)
    unit = test_unit()
    try:
        ran = s.run(scoped(unit, cmd, "run", kind, "--", "touch", str(s.root / "ran")), want=75)
    finally:
        stop(f"/{unit}")
    show(f"$ octo-feather-scratch run {kind} (a hand-made root, its need no box holds)\n{ran.err}")
    assert why in ran.err, ran.err
    assert not (s.root / "ran").exists(), "refused, yet its command ran"
    assert "waits for memory in arrival order (gate-budget.toml memory_wait_seconds 2 s" in ran.err
    assert "refused after 2 s: its memory need exceeds the available memory" in ran.err, ran.err


def spawn_refused(s: Scratch) -> None:
    f = Factory(s)
    try:
        cmd = small(f, 1, WINDOW)
        agent_line(s, cmd, "implementer", "w1:p8", HUGE)
        spawn = f.kit / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-spawn"
        args = ["--workspace", "w1", "--name", "implementer-a", "--role", "implementer"]
        unit = test_unit()
        try:
            err = s.run(scoped(unit, str(spawn), *args, "--cwd", str(f.wt)), want=75).err
        finally:
            stop(f"/{unit}")
        show(f"herdr-spawn outside any run, its memory short: exit 75\n{err}")
        assert re.search(
            r"a spawn of role implementer \(session \S+, pane (w1:p\d+), pid \d+\): refused after"
            r" 1 s",
            err,
        ), err
        assert re.search(
            r"^herdr-spawn: not started: octo-feather-scratch agent refused it, exit 75 \(reason"
            r" above\); closing tab w1:t\d+$",
            err,
            re.MULTILINE,
        ), err
        log = (f.d / "log").read_text().splitlines()
        assert any(x.startswith("tab close w1:t") for x in log), log
        assert not any(x.startswith("agent start ") for x in log), log
        listed = s.run([cmd, "list"]).out
        assert "no factory scratch roots in " in listed, f"its root left: {listed}"
        told = Path(s.run([str(f.kit / "scripts" / "octo-feather-state")]).out) / "director.toml"
        assert not told.exists(), "a director.toml in the scenario's state"
    finally:
        f.close()


SYSTEMD_RUN = shutil.which("systemd-run", path="/usr/bin:/bin") or "systemd-run"


def outside(s: Scratch, *cmd: str) -> str:
    """CMD's stdout, run as a transient service of the box's user manager (its child, so in no
    run's tree), with only S's HOME and state dir set (no OCTO_FEATHER_SCRATCH: the default)."""
    env = [f"--setenv={k}={s.env[k]}" for k in ("HOME", "XDG_STATE_HOME")]
    run = [SYSTEMD_RUN, "--user", "--wait", "--pipe", "--quiet", "--collect", *env, *cmd]
    p = subprocess.run(run, capture_output=True, text=True, check=False)
    assert p.returncode == 0, f"{' '.join(run)}: exit {p.returncode}\n{p.stdout}\n{p.stderr}"
    return p.stdout


def cg_file(where: Path) -> str:
    """The cgroup a command wrote to WHERE (as `cut -d: -f3 /proc/self/cgroup`), once written."""
    for _ in range(400):
        if where.is_file():
            return where.read_text().strip()
        time.sleep(0.05)
    msg = f"{where} never written"
    raise AssertionError(msg)


def written(where: Path) -> str:
    """A shell line writing its cgroup to WHERE, whole (renamed into place)."""
    return f'cut -d: -f3 /proc/self/cgroup > "{where}.tmp"; mv "{where}.tmp" "{where}"'


def covered(s: Scratch) -> None:
    cmd = scratch_world(s)
    where, inside = s.root / "hold-cg", s.root / "inside"
    hold = f"{written(where)}; sleep 60"
    outer_unit, hold_unit = test_unit(), test_unit()
    inner = (
        "env -u OCTO_FEATHER_SCRATCH_ROOT -u OCTO_FEATHER_SCRATCH_KIND"
        f" {SYSTEMD_RUN} --user --scope --quiet --collect --unit {hold_unit}"
        f" \"$0\" run hold -- sh -c '{hold}' &"
        f' while [ ! -e "{where}" ]; do sleep 0.05; done; "$0" memory > "{inside}.tmp";'
        f' mv "{inside}.tmp" "{inside}"; wait'
    )
    outer = subprocess.Popen(
        scoped(outer_unit, cmd, "run", "outer", "--", "sh", "-c", inner, cmd), env=s.env
    )
    try:
        run_unit = cg_file(where).rsplit("/", 1)[-1]
        assert re.fullmatch(r"octo-feather-run-hold-[0-9a-f]{8}\.scope", run_unit), run_unit
        cg_file(inside)
        mine = inside.read_text()
        show(f"$ octo-feather-scratch memory (in the outer run's tree)\n{mine}")
        assert re.search(
            rf"^ +[0-9.]+ [KM]?B  run hold: need .*; {run_unit}$", mine, re.MULTILINE
        ), mine
        box = outside(s, cmd, "memory")
        show(f"$ octo-feather-scratch memory (outside every run)\n{box}")
        assert box.startswith("available: "), box
        assert run_unit not in box, f"the hold run, in another run's tree, reckoned:\n{box}"
    finally:
        stop(f"/{hold_unit}", f"/{outer_unit}")
        outer.wait()


def elsewhere(s: Scratch) -> None:
    cmd = scratch_world(s)
    kind = over()
    where = s.root / "run-cg"
    unit = f"octo-feather-test-{secrets.token_hex(4)}.service"
    env = [f"--setenv={k}={s.env[k]}" for k in ("HOME", "XDG_STATE_HOME", "OCTO_FEATHER_SCRATCH")]
    start = [SYSTEMD_RUN, "--user", "--quiet", "--collect", "--unit", unit, *env]
    s.run([*start, cmd, "run", kind, "--", "sh", "-c", f"{written(where)}; sleep 60"])
    run_cg = ""
    try:
        run_cg = cg_file(where)
        run_unit = run_cg.rsplit("/", 1)[-1]
        assert re.fullmatch(rf"octo-feather-run-{kind}-[0-9a-f]{{8}}\.scope", run_unit), run_unit
        held = rf"^ +[0-9.]+ [KM]?B  run {kind}: need .*; {run_unit}$"
        box = outside(s, cmd, "memory")
        show(f"$ octo-feather-scratch memory (outside every run, the default factory dir)\n{box}")
        assert re.search(held, box, re.MULTILINE), f"a real run elsewhere left out:\n{box}"
        here = s.run([cmd, "memory"]).out
        assert re.search(held, here, re.MULTILINE), f"a real run elsewhere left out here:\n{here}"
    finally:
        stop(run_cg)  # its command ends, so its run and the service


def kernel(s: Scratch, available_mib: int) -> list[str]:
    """The argv prefix running a command over a stood-in kernel (as reckoned binds it): a
    MemAvailable of AVAILABLE_MIB and an empty cgroup tree."""
    k = s.root / "kernel"
    (k / "cgroup").mkdir(parents=True)
    (k / "meminfo").write_text(f"MemAvailable:   {available_mib * 1024} kB\n")
    bind = (
        'mount --bind "$1/meminfo" /proc/meminfo && mount --bind "$1/cgroup" /sys/fs/cgroup'
        ' && shift && exec "$@"'
    )
    unshare = shutil.which("unshare", path="/usr/bin:/bin") or "unshare"
    return [unshare, "-Urm", "sh", "-c", bind, "sh", str(k)]


def director(s: Scratch) -> Callable[[], list[str]]:
    """The scenario's director (director.toml `pane` w1:p9, an idle testkit Herdr agent, reached
    through the kit's own herdr-say); what its pane received so far, as a function."""
    (state(s) / "director.toml").write_text('pane = "w1:p9"\n')
    d = {"name": "director", "pane_id": "w1:p9", "workspace_id": "w1", "tab_id": "w1:t9"}
    herdr = Path(s.env["FAKE_HERDR"])
    (herdr / "agents.json").write_text(json.dumps({"w1:p9": d | {"agent_status": "idle"}}))
    (s.bin / "herdr-say").unlink(missing_ok=True)
    (s.bin / "herdr-say").symlink_to(SAY)  # the kit's own, before any herdr-say the box installed

    def told() -> list[str]:
        """What the director's pane received (the testkit Herdr's prompts, PANE<TAB>TEXT)."""
        got = herdr / "prompts"
        lines = got.read_text().splitlines() if got.exists() else []
        return [x.split("\t", 1)[1] for x in lines if x.startswith("w1:p9\t")]

    return told


class Starts:
    """Runs under test, each `run KIND` of the command over the stood-in kernel in a plain scope
    of its own, its CMD saying `started` then blocking on a fifo of its own until let go; their
    output lines read as they come."""

    HOLD = 'echo "$0" >> "$1"; echo started; read -r _ < "$0"'

    def __init__(self, s: Scratch, cmd: str, pre: list[str]) -> None:
        self.s, self.cmd, self.pre = s, cmd, pre
        self.order = s.root / "order"  # each CMD's fifo, one line as it starts
        self.sel = selectors.DefaultSelector()
        self.procs: dict[str, subprocess.Popen[bytes]] = {}
        self.units: list[str] = []
        self.seen: dict[tuple[str, str], list[str]] = {}
        self.part: dict[tuple[str, str], bytes] = {}

    def start(self, name: str, kind: str, items: int | None = None) -> None:
        fifo = self.s.root / name
        os.mkfifo(fifo)
        unit = test_unit()
        self.units.append(unit)
        hold = ["sh", "-c", self.HOLD, str(fifo), str(self.order)]
        sized = [] if items is None else ["--items", str(items)]
        argv = scoped(unit, *self.pre, self.cmd, "run", *sized, kind, "--", *hold)
        p = subprocess.Popen(
            argv, env=self.s.env, cwd=self.s.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        self.procs[name] = p
        for stream, f in (("out", p.stdout), ("err", p.stderr)):
            assert f is not None
            os.set_blocking(f.fileno(), False)
            self.sel.register(f, selectors.EVENT_READ, (name, stream))
            self.seen[name, stream], self.part[name, stream] = [], b""

    def until(self, name: str, stream: str, pattern: str) -> str:
        """The first line of NAME's STREAM (each '': any) matching PATTERN, reading every
        start's output as it comes until one does; fails once all have ended without it."""
        while True:
            got = [
                x
                for (n, st), lines in self.seen.items()
                if stream in ("", st) and name in ("", n)
                for x in lines
                if re.search(pattern, x)
            ]
            if got:
                return got[0]
            if not self.sel.get_map():
                msg = f"{name} {stream}: no line matching {pattern!r}: {self.seen}"
                raise AssertionError(msg)
            for key, _ in self.sel.select():
                key_id = cast("tuple[str, str]", key.data)
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    self.sel.unregister(key.fileobj)
                    continue
                *lines, self.part[key_id] = (self.part[key_id] + chunk).split(b"\n")
                self.seen[key_id] += [x.decode(errors="replace") for x in lines]

    def started(self, name: str) -> None:
        self.until(name, "out", r"^started$")

    def let_go(self, name: str) -> None:
        """NAME's CMD let end (its fifo written), then its run's exit awaited: 0."""
        with (self.s.root / name).open("w") as f:
            f.write("go\n")
        rc = self.procs[name].wait()
        assert rc == 0, f"{name}: exit {rc}: {self.seen}"

    def starts(self) -> list[str]:
        """The names of the runs whose CMD started, in the order they did."""
        got = self.order.read_text().splitlines() if self.order.exists() else []
        return [Path(x).name for x in got]

    def stop(self) -> None:
        for p in self.procs.values():
            p.kill()
        stop(*(f"/{u}" for u in self.units))
        for p in self.procs.values():
            p.wait()


WAITS = r": waits for memory"


LONG = MEMORY_BUDGET.replace("memory_wait_seconds = 2", "memory_wait_seconds = 600")


def stood_in(s: Scratch) -> tuple[str, Path]:
    """S's world as scratch_world's, but with the testkit's systemd stand-ins (no manager
    answers: each run unscoped, so no scope reserves) and a 600 s wait bound: the command and its
    gate-budget.toml."""
    cmd = scratch_world(s)
    s.link_fakes(ROOT)
    budget = Path(cmd).parents[1] / "gate-budget.toml"
    budget.write_text(LONG)
    return cmd, budget


def raced(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    told = director(s)
    memory_line(s, "gate-fast", 400 * MIB)  # its need 500.0 MB
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    try:
        runs.start("a", "gate-fast")
        runs.start("b", "gate-fast")
        runs.until("", "out", "^started$")  # whichever is admitted first, the other waits
        first = runs.starts()[0]
        other = "b" if first == "a" else "a"
        waits = runs.until(other, "", rf"{WAITS}|^started$")
        assert runs.starts() == [first], f"both admitted at once: {runs.seen}"
        show(f"{other}: {waits}")
        mem = s.run([*pre, cmd, "memory"]).out
        show(f"$ octo-feather-scratch memory (one run admitted, one waiting)\n{mem}")
        assert re.search(
            r"^available: 300\.0 MB = MemAvailable \(/proc/meminfo\) 800\.0 MB - 500\.0 MB"
            r" reserved",
            mem,
            re.MULTILINE,
        ), mem
        assert re.search(
            r"^  a gate-fast run in .+ \(pid \d+\): need 500\.0 MB, waiting since \S+Z",
            mem,
            re.MULTILINE,
        ), mem
        runs.let_go(first)
        runs.started(other)
        assert runs.starts() == [first, other], runs.starts()
        runs.let_go(other)
    finally:
        runs.stop()
    assert told() == [], f"the director told of an ordinary wait: {told()}"
    log = memory_lines(s)
    show("scratch-memory.log:\n" + "\n".join(log))
    assert len(log) == 2, log  # the wait's start, then its end
    assert log[0].endswith("(not told: an ordinary wait)"), log
    assert re.search(r" ended its wait: admitted after \d+s$", log[1]), log


def ordered(s: Scratch) -> None:
    cmd, budget = stood_in(s)
    told = director(s)
    for kind, peak in (("hold", 400), ("big", 480), ("small", 200)):
        memory_line(s, kind, peak * MIB)  # needs 500, 600 and 250 MB
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    try:
        runs.start("hold", "hold")
        runs.started("hold")
        runs.start("big", "big")
        runs.until("big", "", rf"{WAITS}|^started$")
        assert runs.starts() == ["hold"], f"the big run let in beside the hold: {runs.seen}"
        runs.start("small", "small")
        got = runs.until("small", "", rf"{WAITS}|^started$")
        assert runs.starts() == ["hold"], f"the small run took the big one's room: {runs.seen}"
        show(f"small: {got}\n$ octo-feather-scratch memory\n{s.run([*pre, cmd, 'memory']).out}")
        runs.let_go("hold")
        runs.started("big")
        assert runs.starts() == ["hold", "big"], runs.starts()
        runs.let_go("big")
        runs.started("small")
        runs.let_go("small")
        assert runs.starts() == ["hold", "big", "small"], runs.starts()
    finally:
        runs.stop()
    assert told() == [], f"the director told of an ordinary wait: {told()}"

    budget.write_text(MEMORY_BUDGET)  # a 2 s bound
    (s.root / "order").unlink()
    for name in ("hold", "big"):
        (s.root / name).unlink()
    runs = Starts(s, cmd, pre)
    try:
        runs.start("hold", "hold")
        runs.started("hold")
        runs.start("big", "big")
        past = runs.until("big", "", r": lane \S+, (past the bound|refused): |^started$")
        show(f"big, past its 2 s bound: {past}")
        assert "past the bound" in past, past
        runs.let_go("hold")
        runs.started("big")
        runs.let_go("big")
    finally:
        runs.stop()
    calls = told()
    show(f"director received: {calls}")
    assert len(calls) == 1, calls
    assert re.match(
        r"octo-feather-scratch: lane \S+, past the bound: a big run in .+ \(pid \d+\) ", calls[0]
    ), calls


def backfilled(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    told = director(s)
    for kind, peak in (("hold", 400), ("big", 480), ("small", 80)):
        memory_line(s, kind, peak * MIB)  # needs 500, 600 and 100 MB
    agent_line(s, cmd, "implementer", "w1:p8", 80 * MIB)  # its need 100.0 MB
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    big = r"a big run in .+ \(pid \d+\)"
    try:
        runs.start("hold", "hold")
        runs.started("hold")
        runs.start("big", "big")
        runs.until("big", "", rf"{WAITS}|^started$")
        spawn = s.run([*pre, cmd, "need", "--role", "implementer"]).out
        show(f"$ octo-feather-scratch need --role implementer (a big run waiting)\n{spawn}")
        assert re.search(
            rf"^room: 200\.0 MB, the least of the available 300\.0 MB and the tightest a waiter"
            rf" ahead could start in \({big} has 200\.0 MB over its need at 800\.0 MB, once some"
            r" reserving holders end and the waiters before it start\); 600\.0 MB held for 1 start"
            r" waiting ahead, in arrival order:$",
            spawn,
            re.MULTILINE,
        ), spawn
        assert re.search(rf"^ +600\.0 MB  {big}, waiting since \S+Z$", spawn, re.MULTILINE), spawn
        assert re.search(
            rf"^admitted by backfill: the room covers the need, past 1 start waiting ahead"
            rf" \({big}\); a spawn of role implementer would start now$",
            spawn,
            re.MULTILINE,
        ), spawn
        for name in ("a", "b"):
            runs.start(name, "small")
            runs.started(name)
        assert runs.starts() == ["hold", "a", "b"], f"not backfilled: {runs.seen}"
        runs.start("c", "small")
        got = runs.until("c", "", rf"{WAITS}|^started$")
        assert runs.starts() == ["hold", "a", "b"], f"the third took the big one's room: {got}"
        mem = s.run([*pre, cmd, "memory"]).out
        show(f"$ octo-feather-scratch memory (two backfilled, one waiting)\n{mem}")
        passed = re.findall(
            rf"^ +100\.0 MB  a small run in .+ \(pid \d+\): need 100\.0 MB, memory\.current 0 B;"
            rf" admitted: reserves its need until a scope reserves it; backfilled past {big};",
            mem,
            re.MULTILINE,
        )
        assert len(passed) == 2, mem
        runs.let_go("hold")
        runs.started("big")
        assert runs.starts() == ["hold", "a", "b", "big"], runs.starts()
        runs.let_go("a")
        runs.started("c")
        for name in ("b", "big", "c"):
            runs.let_go(name)
        assert runs.starts() == ["hold", "a", "b", "big", "c"], runs.starts()
    finally:
        runs.stop()
    assert told() == [], f"the director told of an ordinary wait: {told()}"


def released(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    for kind, peak in (("hold-a", 240), ("hold-b", 160), ("big", 480), ("small", 80)):
        memory_line(s, kind, peak * MIB)  # needs 300, 200, 600 and 100 MB
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    try:
        for name in ("hold-a", "hold-b"):
            runs.start(name, name)
            runs.started(name)
        runs.start("big", "big")
        runs.until("big", "", rf"{WAITS}|^started$")
        runs.start("small", "small")
        got = runs.until("small", "", rf"{WAITS}|^started$")
        assert runs.starts() == ["hold-a", "hold-b"], (
            f"the small one took the big one's room: {got}"
        )
        runs.let_go("hold-a")
        runs.started("big")
        assert runs.starts() == ["hold-a", "hold-b", "big"], runs.starts()
        runs.let_go("big")
        runs.started("small")
        for name in ("hold-b", "small"):
            runs.let_go(name)
    finally:
        runs.stop()


def starved(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    for kind, peak in (("hold", 400), ("big", 480), ("huge", 600), ("small", 80)):
        memory_line(s, kind, peak * MIB)  # needs 500, 600, 750 and 100 MB
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    try:
        runs.start("hold", "hold")
        runs.started("hold")
        for name in ("big", "huge"):
            runs.start(name, name)
            runs.until(name, "", rf"{WAITS}|^started$")
        runs.start("small", "small")
        got = runs.until("small", "", rf"{WAITS}|^started$")
        assert runs.starts() == ["hold"], f"the small one took the huge one's room: {got}"
        runs.let_go("hold")
        runs.started("big")
        runs.let_go("big")
        runs.started("huge")
        assert runs.starts() == ["hold", "big", "huge"], runs.starts()
        runs.let_go("huge")
        runs.started("small")
        runs.let_go("small")
    finally:
        runs.stop()


def beside(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    told = director(s)
    d = state(s)
    for items, peak in ((6, 80), (300, 480)):  # needs 100 and 600 MB by size, 600 MB the kind's
        line = {"kind": "gate-fast", "start": "2026-12-18T00:00:00Z", "end": time.time()}
        line |= {"cwd": "/elsewhere", "pid": 1, "exit": 0, "peak": MIB, "samples": 1}
        line |= {"memory_peak": peak * MIB, "parent": None, "items": items}
        with (d / "scratch-peaks.jsonl").open("a") as out:
            out.write(json.dumps(line) + "\n")
    pre = kernel(s, 800)
    runs = Starts(s, cmd, pre)
    try:
        runs.start("large", "gate-fast", 300)
        runs.started("large")
        worst = s.run([*pre, cmd, "need", "gate-fast"], want=75).out
        show(f"$ octo-feather-scratch need gate-fast (the kind's worst, a large run held)\n{worst}")
        assert "memory: 600.0 MB for a gate-fast run (memory peak 480.0 MB + 25% margin;" in worst
        assert re.search(r"^short: 400\.0 MB more available memory needed;", worst, re.MULTILINE)
        runs.start("small", "gate-fast", 6)
        got = runs.until("small", "", rf"{WAITS}|^started$|a selection of 6 items")
        show(f"small: {got}")
        assert re.fullmatch(
            r"octo-feather-scratch: run gate-fast: a selection of 6 items, memory need 100\.0 MB"
            r" \(memory peak 80\.0 MB \+ 25% margin; the largest of 1 gate-fast run in its size"
            r" bucket, up to 6 items, in the last 7 days .*",
            got,
        ), got
        runs.started("small")
        assert runs.starts() == ["large", "small"], f"the small run waited: {runs.seen}"
        assert not any(re.search(WAITS, x) for x in runs.seen["small", "err"]), runs.seen
        runs.let_go("small")
        runs.let_go("large")
    finally:
        runs.stop()
    assert told() == [], f"the director told of an admission at once: {told()}"


def handed(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    agent_line(s, cmd, "implementer", "w1:p8", 400 * MIB)  # its need 500.0 MB
    pre = kernel(s, 800)
    unit = test_unit()
    spawn = [cmd, "agent", "s-1", "--pane", "w1:p5", "--role", "implementer"]
    try:
        s.run(scoped(unit, *pre, *spawn))
    finally:
        stop(f"/{unit}")
    need = [*pre, cmd, "need", "--role", "implementer"]
    spawned = (
        r"^ +500\.0 MB  a spawn of role implementer \(session s-1, pane w1:p5, pid \d+\): need"
    )
    before = s.run(need, want=75).out
    assert re.search(spawned, before, re.MULTILINE), before

    # Its pane's scope made, its role not yet written (adopt writes it after): it reserves nothing.
    scope = s.root / "kernel" / "cgroup" / "user.slice" / "octo-feather-agent-w1:p5-0123abcd.scope"
    scope.mkdir(parents=True)
    (scope / "memory.current").write_text(f"{10 * MIB}\n")
    gap = s.run(need, want=75).out  # 0 were the spawn's reservation dropped with nothing for it
    show(f"$ octo-feather-scratch need --role implementer (its scope, no role yet)\n{gap}")
    assert re.search(spawned, gap, re.MULTILINE), gap
    assert "reserve nothing, no role written (adopted before #1621): agent w1:p5" in gap, gap

    os.setxattr(scope, "user.octo-feather.role", b"implementer")
    os.setxattr(scope, "user.octo-feather.started", str(int(time.time())).encode())
    held = s.run(need, want=75).out
    show(f"$ octo-feather-scratch need --role implementer (its role written)\n{held}")
    assert not re.search(spawned, held, re.MULTILINE), f"reserved twice:\n{held}"
    assert re.search(
        r"^ +490\.0 MB  agent w1:p5 \(implementer\): need 500\.0 MB, memory\.current 10\.0 MB;"
        r" starting: ",
        held,
        re.MULTILINE,
    ), held


def noticed(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    told = director(s)
    gate = s.root / "say-gate"
    os.mkfifo(gate)
    say = s.bin / "herdr-say"  # the kit's, each call held on GATE while it is there
    say.unlink()
    say.write_text(f'#!/bin/sh\n[ -p "{gate}" ] && read -r _ < "{gate}"\nexec "{SAY}" "$@"\n')
    say.chmod(0o755)
    memory_line(s, "huge", 800 * MIB)  # its need 1000 MiB, over the MemAvailable of 800 MiB
    runs = Starts(s, cmd, kernel(s, 800))
    try:
        runs.start("a", "huge")
        runs.start("b", "huge")
        runs.until("a", "err", WAITS)
        runs.until("b", "err", WAITS)  # both waits begun, the first notice held in herdr-say
        with gate.open("w") as g:  # opened once a held herdr-say reads it
            gate.unlink()  # no later call held
            g.write("go\n")
        shortage = r": lane \S+, MemAvailable under the need: .* \((told|not told)[^()]*\)$"
        got = [runs.until(n, "err", shortage) for n in ("a", "b")]
        show("\n".join(got))
    finally:
        runs.stop()
    calls = told()
    assert len(calls) == 1, f"two same-lane waits of one cause, told {len(calls)} times: {calls}"
    assert sorted("(told w1:p9)" in x for x in got) == [False, True], got
    assert any(
        re.search(r"\(not told: lane \S+ told of MemAvailable under the need at ", x) for x in got
    )


SHORTAGE = (  # a shortage notice as MEMORY_LOG logs it: its lane, its text, whether told
    r"^\S+Z memory: octo-feather-scratch: lane (\S+), MemAvailable under the need: (.*)"
    r" \(((?:not )?told[^()]*)\)$"
)


def text(p: Path) -> str:
    return p.read_text() if p.exists() else ""


def waited(s: Scratch, cmd: list[str], space: str) -> tuple[str, str]:
    """A run of over-need kind huge (CMD), of lane SPACE, waiting: its shortage notice's text as
    MEMORY_LOG logs it, told the director, then `memory` while it waits; then SIGTERM ends it."""
    log = state(s) / "scratch-memory.log"
    s.env["HERDR_WORKSPACE_ID"] = space  # a lane of its own: each notice told
    out = s.root / f"{space}.err"
    with out.open("w") as err:
        p = subprocess.Popen([*cmd, "run", "huge", "--", "true"], env=s.env, cwd=s.root, stderr=err)
    try:
        got: list[re.Match[str]] = []
        for _ in range(600):
            got = [m for x in text(log).splitlines() if (m := re.match(SHORTAGE, x))]
            if got and got[-1][1] == space:
                break
            assert p.poll() is None, f"run ended, not waiting: {text(out)}"
            time.sleep(0.05)
        assert [m[1] for m in got[-1:]] == [space], f"no notice of lane {space}: {text(log)}"
        listed = s.run([*cmd, "memory"]).out
        p.terminate()  # SIGTERM: its wait ends, logged
        assert p.wait() == 128 + signal.SIGTERM, text(out)
    finally:
        p.kill()
        p.wait()
    assert got[-1][3] == "told w1:p9", got[-1][0]
    return got[-1][2], listed


def noticed_scratch(s: Scratch) -> None:
    cmd, _ = stood_in(s)
    shutil.copy2(ROOT / "scripts" / "handoff_log.py", Path(cmd).parent)  # list's lanes reader
    told = director(s)
    memory_line(s, "huge", 800 * MIB)  # its need 1000 MiB, over the MemAvailable of 800 MiB
    pre = kernel(s, 800)
    pre[1] += "C"  # a cgroup namespace of its own too: inside no run, with no systemd scope

    s.env["OCTO_FEATHER_SCRATCH"] = str(s.root / "no-root")
    before, _ = waited(s, [*pre, cmd], "w7")
    assert before.endswith("; largest holders: no kit scope"), before
    f = Path(tempfile.mkdtemp(prefix="of-notice-", dir="/dev/shm"))  # a real tmpfs
    try:
        s.env["XDG_STATE_HOME"] = str(s.root / "state")
        s.env["OCTO_FEATHER_SCRATCH"] = str(f)
        agent_root(s, state(s) / "lanes" / "gh1.handoffs.jsonl", "a1", "w1:p2", 2)
        agent_root(s, state(s) / "lanes" / "gh2.handoffs.jsonl", "b1", "w2:p2", 1)
        nobody = Path(s.run([cmd, "agent", "zz", "--pane", "w9:p9"]).out)
        (nobody / "copy").write_bytes(b"\1" * MIB)
        held, listed = waited(s, [*pre, cmd], "w8")
    finally:
        shutil.rmtree(f)
    show(f"notice, no root: {before}\nnotice, in memory: {held}")
    show(f"$ octo-feather-scratch memory\n{listed}")
    assert held.startswith(before.split(" (pid ", 1)[0]), (before, held)
    tail = (
        f"; largest holders: no kit scope; scratch held in memory: 4.0 MB (factory dir {f} on"
        " tmpfs; named, not reserved), largest by lane: session default lane gh1 2.0 MB;"
        " session default lane gh2 1.0 MB; (unattributed) 1.0 MB"
    )
    assert held.endswith(tail), held
    assert told()[-1].endswith(tail), told()
    waiting = r"^  .*huge.*\(.*pid \d+\): need 1000\.0 MB, waiting since \S+Z "
    assert re.search(waiting, listed, re.MULTILINE), listed
    after = s.run([*pre, cmd, "memory"]).out
    assert re.search(r"^waiting for memory: none ", after, re.MULTILINE), after
    log = state(s) / "scratch-memory.log"
    ends = [x for x in log.read_text().splitlines() if " ended its wait: stopped by signal 15" in x]
    assert len(ends) == 2, log.read_text()  # a's and b's


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(
        demo,
        reckoned,
        refused,
        nested,
        hand_made,
        spawn_refused,
        covered,
        elsewhere,
        raced,
        ordered,
        backfilled,
        released,
        starved,
        beside,
        handed,
        noticed,
        noticed_scratch,
    )
