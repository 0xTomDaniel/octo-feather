"""`octo-feather-scratch run KIND -- CMD` (#1597; owner ruling 2026-12-07 #1541; the rule:
scripts/octo-feather-scratch --help, Run scope), end to end
against the box's real systemd user manager, as tests/gate/kit/agent_scope.py proves agent scopes:
the command run as a command, each caller inside an agent scope a scenario makes with the real
systemd-run (octo-feather-agent-probe-<hex>.scope, or the unit adopt names for pane w1:p1), so
no run here is inside the gate's own run scope. Each scope a scenario makes is stopped when it
ends, pass or fail. The factory dir and the peaks file are the scenario's own (scratch_need.py's
world), the command a kit copy's with small memory needs (world), so no start here waits for
memory.

demo: the ticket's demo, `run probe -- python3 -c "bytearray(300 << 20)"`, exits 0, and the last
peaks line names kind probe, a memory peak of at least 300 MiB beside its disk peak.
scoped: CMD runs in octo-feather-run-probe-<hex>.scope, PartOf and BindsTo the caller's agent
scope, every member (CMD and its child) at 900, the table's run value (director's ruling on
#1557); green, red (exit 3) and SIGTERMed (exit 143) the scope is gone after, its cgroup removed
and a job CMD detached ended, each line with a memory peak.
oom_alone: a 64 MiB MemoryMax (no swap) set on a live run scope, CMD allocating past it is killed
by the kernel there (exit 137, its memory peak recorded at the limit); the caller's agent scope
and its shell, a sibling agent scope and the user manager live on.
close_ends_runs: `herdr-close w1:t1` over pane w1:p1, whose agent scope runs a run, ends the run's
scope and CMD.
bounds: a run inside a run stays in the outer run's scope (named on stderr; its line no memory
peak, the outer's one); with no reachable user manager CMD runs unscoped, in its caller's cgroup,
named, its line no memory peak.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, cast

from agent_scope import (
    active,
    alive,
    gone,
    labelled,
    manager_adj,
    probe,
    read_pid,
    scope_of,
    show,
    stop,
)
from agent_scope import world as herdr_world
from scratch_need import memory_kit
from scratch_need import world as scratch_world
from testkit import ROOT, Scratch, main

if TYPE_CHECKING:
    from collections.abc import Generator

ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"
RUN_ADJ = 900  # the run class's oom_score_adj: director's ruling on #1557 (issuecomment-7470792488)
RUN_UNIT = re.compile(r"/octo-feather-run-probe-[0-9a-f]{8}\.scope")
MIB = 1 << 20


def world(s: Scratch) -> str:
    """S's world: the box's real busctl and systemctl, its own factory dir and peaks file, and a
    kit copy of the command whose gate-budget.toml seeds small memory needs and a 2 s wait
    (scratch_need.py memory_kit), so a start here is admitted at once (octo-feather-scratch
    --help, Memory admission); the copy's command."""
    herdr_world(s, {})
    scratch_world(s)
    return memory_kit(s)


def memory_line(s: Scratch, kind: str, memory: int, d: Path | None = None) -> None:
    """A KIND run's line with a memory peak MEMORY (the command's PEAKS form) in state dir D, by
    default S's (scratch_need.py world)."""
    d = d or s.root / "state" / "octo-feather"
    d.mkdir(parents=True, exist_ok=True)
    line = {"kind": kind, "start": "2026-12-08T00:00:00Z", "end": time.time(), "cwd": "/elsewhere"}
    line |= {"pid": 1, "exit": 0, "peak": MIB, "memory_peak": memory, "samples": 1}
    with (d / "scratch-peaks.jsonl").open("a") as out:
        out.write(json.dumps(line | {"parent": None}) + "\n")


def lines(s: Scratch) -> list[dict[str, object]]:
    """The scenario's peaks lines (scratch_need.py's state dir)."""
    f = s.root / "state" / "octo-feather" / "scratch-peaks.jsonl"
    return [cast("dict[str, object]", json.loads(x)) for x in f.read_text().splitlines()]


def in_agent(unit: str, *cmd: str) -> list[str]:
    """CMD run as a scope UNIT holds it (systemd-run execs it there), as an agent's Pi runs it,
    the scope labelled with this world's factory dir (agent_scope.labelled)."""
    return [
        "systemd-run",
        "--user",
        "--scope",
        "--quiet",
        "--collect",
        "--unit",
        unit,
        *labelled(*cmd),
    ]


def agent_unit() -> str:
    return f"octo-feather-agent-probe-{secrets.token_hex(4)}.scope"


@contextmanager
def stopped(*units: str) -> Generator[None]:
    """UNITS stopped on leaving, pass or fail."""
    try:
        yield
    finally:
        stop(*(f"/{u}" for u in units))


def demo(s: Scratch) -> None:
    """The ticket's demo, in an agent scope."""
    cmd = world(s)
    unit = agent_unit()
    with stopped(unit):
        cmd = [cmd, "run", "probe", "--", "python3", "-c", "bytearray(300 << 20)"]
        s.run(in_agent(unit, *cmd))
    last = lines(s)[-1]
    show(f"last peaks line: {json.dumps(last)}")
    assert last["kind"] == "probe", last
    assert last["exit"] == 0, last
    assert isinstance(last["peak"], int), last
    assert isinstance(last["memory_peak"], int), last
    assert last["memory_peak"] >= 300 * MIB, last


# CMD: its cgroup, its oom_score_adj and its child's, a detached job's pid, then exit $RC once the
# scenario has read its scope (the file go).
PROBE = """
cut -d: -f3 /proc/self/cgroup > "$OUT/cg"
cat /proc/self/oom_score_adj > "$OUT/adj"
sleep 300 & cat /proc/$!/oom_score_adj > "$OUT/child-adj"; kill $!
(setsid sleep 300 </dev/null >/dev/null 2>&1 & echo $! > "$OUT/job.tmp")
mv "$OUT/job.tmp" "$OUT/job"
until [ -e "$OUT/go" ]; do sleep 0.05; done
exit "$RC"
"""


def scoped(s: Scratch) -> None:
    """Green, red and SIGTERMed runs, each in its own run scope bound to the caller's agent
    scope, gone after."""
    cmd = world(s)
    unit = agent_unit()
    run = [cmd, "run", "probe", "--", "sh", "-c", PROBE]
    with stopped(unit):
        for how, rc in (("green", 0), ("red", 3), ("SIGTERM", 143)):
            out = s.root / how
            out.mkdir()
            env = s.env | {"OUT": str(out), "RC": str(rc)}
            p = subprocess.Popen(in_agent(unit, *run), env=env)
            try:
                job = read_pid(out / "job")
                cg = (out / "cg").read_text().strip()
                assert RUN_UNIT.search(cg), (how, cg)
                assert cg.endswith(".scope"), (how, cg)
                run_unit = cg.rsplit("/", 1)[1]
                shown = ["systemctl", "--user", "show", run_unit, "-p", "PartOf", "-p", "BindsTo"]
                props = subprocess.run(shown, capture_output=True, text=True, check=True).stdout
                assert sorted(props.split()) == [f"BindsTo={unit}", f"PartOf={unit}"], props
                adj = [(out / f).read_text().strip() for f in ("adj", "child-adj")]
                assert adj == [str(RUN_ADJ)] * 2, (how, adj)
                if how == "SIGTERM":
                    os.kill(p.pid, signal.SIGTERM)  # systemd-run --scope execs the command
                else:
                    (out / "go").touch()
                assert p.wait(timeout=60) == rc, (how, p.returncode)
            finally:
                p.kill()
            assert not active(run_unit), f"{how}: {run_unit} still active"
            assert not Path(f"/sys/fs/cgroup{cg}").exists(), f"{how}: {cg} left"
            assert gone(job), f"{how}: the job {job} CMD detached still runs"
            last = lines(s)[-1]
            assert (last["kind"], last["exit"]) == ("probe", rc), last
            assert isinstance(last["memory_peak"], int), last
            assert last["memory_peak"] > 0, last
            show(f"{how}: exit {rc}, {run_unit} (PartOf, BindsTo {unit}; members {adj}) gone")


# CMD: waits for its MemoryMax, then allocates 16 MiB at a time, each written; at most 256 MiB.
HOG = "b = [b'\\1' * (16 << 20) for _ in range(16)]; print('lived')"
OOM = f'echo $$ > "$OUT/cmd"; until [ -e "$OUT/go" ]; do sleep 0.05; done; exec python3 -c "{HOG}"'


def waited(f: Path, seconds: float = 60) -> int:
    """The number F holds once written, waiting up to SECONDS."""
    for _ in range(int(seconds / 0.05)):
        if f.is_file() and f.read_text().strip():
            return int(f.read_text())
        time.sleep(0.05)
    msg = f"nothing in {f} after {seconds} s"
    raise AssertionError(msg)


def oom_alone(s: Scratch) -> None:
    """An over-allocation in a run scope past its MemoryMax kills the run alone."""
    cmd = world(s)
    manager, _ = manager_adj()
    unit = agent_unit()
    out = s.root / "oom"
    out.mkdir()
    scratch = '"$0" run probe -- sh -c "$INNER"; echo $? > "$OUT/rc"; exec sleep 300'
    env = s.env | {"OUT": str(out), "INNER": OOM}
    with stopped(unit), probe(s) as (peer, peer_shell, _):
        shell = subprocess.Popen(in_agent(unit, "sh", "-c", scratch, cmd), env=env)
        try:
            cmd = read_pid(out / "cmd")
            cg = scope_of(cmd)
            run_unit = cg.rsplit("/", 1)[1]
            assert RUN_UNIT.search(cg), cg
            limit = ["systemctl", "--user", "set-property", "--runtime", run_unit]
            subprocess.run([*limit, "MemoryMax=64M", "MemorySwapMax=0"], check=True)
            (out / "go").touch()
            rc = waited(out / "rc")
            show(f"run {run_unit} past MemoryMax=64M: scratch exit {rc}")
            assert rc == 128 + signal.SIGKILL, rc
            assert gone(cmd), f"CMD {cmd} still runs"
            assert not active(run_unit), f"{run_unit} still active"
            last = lines(s)[-1]
            assert last["exit"] == rc, last
            assert isinstance(last["memory_peak"], int), last
            assert 0 < last["memory_peak"] <= 64 * MIB, last
            assert alive(shell.pid), "the caller's agent shell was killed"
            assert active(unit), f"the caller's {unit} ended"
            assert alive(peer_shell), "the sibling agent was killed"
            assert active(peer), f"the sibling {peer} ended"
            assert alive(manager), "the user manager was killed"
            assert manager_adj()[0] == manager, "the user manager restarted"
            show(f"after: {unit} and its shell alive, {peer} active, manager {manager}; {last}")
        finally:
            shell.kill()


def close_ends_runs(s: Scratch) -> None:
    """`herdr-close w1:t1` over an agent scope running a run ends the run's scope."""
    cmd = world(s)
    unit = f"octo-feather-agent-w1:p1-{secrets.token_hex(4)}.scope"  # as adopt names it
    out = s.root / "close"
    out.mkdir()
    shell_cmd = '"$0" run probe -- sh -c "$INNER" & exec sleep 300'
    env = s.env | {"OUT": str(out), "INNER": 'echo $$ > "$OUT/cmd"; exec sleep 300'}
    with stopped(unit):
        shell = subprocess.Popen(in_agent(unit, "sh", "-c", shell_cmd, cmd), env=env)
        try:
            cmd = read_pid(out / "cmd")
            run_unit = scope_of(cmd).rsplit("/", 1)[1]
            assert active(run_unit), run_unit
            pane = {"name": "", "pane_id": "w1:p1", "workspace_id": "w1", "tab_id": "w1:t1"}
            herdr_world(s, {"w1:p1": pane | {"agent_status": "none", "shell_pid": shell.pid}})
            said = s.run([str(ASSETS / "herdr-close"), "w1:t1"]).out
            show(f"herdr-close w1:t1: {said}")
            assert gone(cmd), f"CMD {cmd} still runs"
            assert not active(run_unit), f"{run_unit} still active"
        finally:
            shell.kill()


def bounds(s: Scratch) -> None:
    """A run inside a run stays in the outer scope; no user manager: unscoped, named."""
    cmd = world(s)
    unit = agent_unit()
    where = "cut -d: -f3 /proc/self/cgroup"
    with stopped(unit):
        nested = [cmd, "run", "outer", "--", cmd, "run", "inner", "--", "sh", "-c", where]
        ran = s.run(in_agent(unit, *nested))
        assert re.search(r"/octo-feather-run-outer-[0-9a-f]{8}\.scope$", ran.out), ran.out
        assert "run inner: a inner run inside the run of root " in ran.err, ran.err
        assert "no memory peak of its own" in ran.err, ran.err
        inner, outer = lines(s)[-2:]
        assert (inner["kind"], inner["memory_peak"]) == ("inner", None), inner
        assert outer["kind"] == "outer", outer
        assert isinstance(outer["memory_peak"], int), outer
        show(f"nested: inner in {ran.out.rsplit('/', 1)[1]}; {ran.err}")
        off = ["env", "-u", "DBUS_SESSION_BUS_ADDRESS", f"XDG_RUNTIME_DIR={s.root}/none"]
        ran = s.run(in_agent(unit, *off, cmd, "run", "probe", "--", "sh", "-c", where))
        assert ran.out.endswith(f"/{unit}"), ran.out
        assert "no reachable systemd user manager (busctl: " in ran.err, ran.err
        assert "CMD runs unscoped, no memory peak recorded" in ran.err, ran.err
        last = lines(s)[-1]
        assert (last["kind"], last["memory_peak"]) == ("probe", None), last
        show(f"no manager: CMD in {unit}; {ran.err}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(demo, scoped, oom_alone, close_ends_runs, bounds)
