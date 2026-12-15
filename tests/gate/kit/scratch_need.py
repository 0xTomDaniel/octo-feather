"""A run's measured disk need (owner ruling 2026-12-06 #694, #1513), through
scripts/octo-feather-scratch as a command, in a factory dir and a state dir of the scenario's own
(OCTO_FEATHER_SCRATCH, XDG_STATE_HOME), so nothing here reads or writes the box's peaks. Low free
space is faked through the need the command reads, a recorded peak no filesystem holds, never by
filling the disk.

follows: with nothing measured, `need gate` prints the df line, the free space and the default
need (exit 0); a gate run that wrote 3 MB records its peak, and the next `need gate` is that peak
plus the 25% margin, naming the run (its start, cwd and exit); a recorded 4 MiB gate peak needs
5.0 MB (a worked example); a qc run whose gate run inside it
wrote 6 MB records a qc peak of at least that, and the gate need follows the larger run.
refused: a recorded gate peak over the filesystem's size: `need gate` exits 75 with the df line,
the need and its source run, and the holders: a stale root and a live one by size with their state,
and the largest entry beside the factory dir; `run gate` refuses at once, exit 75, the same report
on stderr, its command never run; a qc run (no such peak) still runs.
memory: in a kit copy whose gate-budget.toml seeds [memory_need] run 3 MiB, gate-select 1 MiB,
worker 2 MiB, supervisor 4 MiB (small, so the box's own scopes reserve next to nothing): with
nothing recorded, `need gate` prints the run default beside the default disk need, `need
gate-select` its own seed, `need worker` the run default (a class's key seeds agents only), and
`need --role implementer` and `--role supervisor` their class's default (implementer a worker); a
gate line with a 4 MiB memory peak (a line with none passed over) makes `need gate`'s memory need
5.0 MB from that line, its number named, its disk need as before; two implementer agent lines
(agent-peak) of 1 MiB and 1.5 MiB leave the implementer's need at its class's 2.0 MB, the floor
(#1621), naming the median's (the larger's) 1.9 MB; a third of 4 MiB, a minority of one, leaves
it there (the median of 3, #1683), and two more of 4 MiB, a majority, make it 5.0 MB from the
first of them, a code-reviewer's line aside; `need` with both or neither of KIND and --role is
refused. Each `need` here exits 0, its start admitted now.
kinds: in a kit copy (gate_recipes_first.py's; its whole-suite run records kind gate:
check_tests), `just check-tests` with one test item (no static recipe) records one run of kind
gate-select and `just fast` one of kind gate-fast, each named by `need KIND`, and no gate run (the
kind rule: the justfile's check-tests).
check_tests: a kit copy's `just check-tests` (gate_scratch.py's world) green records a gate peak
`need gate` names; with a gate peak no filesystem holds recorded after it, the next `just
check-tests` refuses at once, non-zero, with the df line, the need and the holders, and no item
runs.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import time
from pathlib import Path

from gate_recipes_first import UNREAD, kit_copy, no_pnpm
from gate_scratch import env as gate_env
from gate_scratch import world as gate_world
from testkit import ROOT, Scratch, main

HUGE = 1 << 60  # bytes: more than any filesystem a box holds
NEED = re.compile(
    r"^need: ([0-9.]+) ([KMG]?B) for a ([\w-]+) run \(peak ([0-9.]+) ([KMG]?B) \+ 25% margin;"
    r" the largest of (\d+) [\w-]+ runs? in the last 7 days: started (\S+) in (.+), exit (\d+);",
    re.MULTILINE,
)
UNITS = {"B": 1, "KB": 1 << 10, "MB": 1 << 20, "GB": 1 << 30}


def world(s: Scratch) -> Path:
    f = s.root / "factory"
    s.env |= {
        "OCTO_FEATHER_SCRATCH": str(f),
        "XDG_STATE_HOME": str(s.root / "state"),
        "HERDR_SESSION": "",
    }
    s.env.pop("OCTO_FEATHER_SCRATCH_ROOT", None)
    return f


def mb(n: str, unit: str) -> float:
    return float(n) * UNITS[unit] / (1 << 20)


def need_of(out: str) -> dict[str, object]:
    m = NEED.search(out)
    assert m, f"no measured need line:\n{out}"
    need, nu, kind, peak, pu, count, start, cwd, rc = m.groups()
    return {
        "need": mb(need, nu),
        "kind": kind,
        "peak": mb(peak, pu),
        "count": int(count),
        "start": start,
        "cwd": cwd,
        "exit": int(rc),
    }


def df_line(out: str) -> None:
    first = out.splitlines()[:2]
    assert len(first) == 2, f"want df's header and line:\n{out}"
    assert first[0].startswith("Filesystem"), f"want df's header first:\n{out}"
    assert first[1].split()[-1].startswith("/"), f"want df's line:\n{out}"


def huge(s: Scratch, kind: str, peak: int = HUGE) -> None:
    """A KIND PEAK (default: one no filesystem holds), recorded as a run's line (the command's
    PEAKS form)."""
    line = {
        "kind": kind,
        "start": "2026-12-06T00:00:00Z",
        "end": time.time(),
        "cwd": "/elsewhere",
        "pid": 1,
        "exit": 0,
        "peak": peak,
        "samples": 1,
        "parent": None,
    }
    d = Path(s.env.get("XDG_STATE_HOME") or s.root / "state") / "octo-feather"
    d.mkdir(parents=True, exist_ok=True)
    with (d / "scratch-peaks.jsonl").open("a") as out:
        out.write(json.dumps(line) + "\n")


def follows(s: Scratch) -> None:
    world(s)
    cmd = memory_kit(s)  # its memory need small: each start admitted at once
    fresh = s.run([cmd, "need", "gate"]).out
    df_line(fresh)
    assert re.search(r"^free: [0-9.]+ [KMG]?B on the filesystem holding ", fresh, re.MULTILINE), (
        fresh
    )
    assert "need: 2.0 GB for a gate run (the default 2.0 GB: no gate run measured yet" in fresh
    assert fresh.endswith("enough: the free space covers the need"), fresh

    s.run([cmd, "run", "gate", "--", "sh", "-c", 'head -c 3000000 /dev/zero > "$TMPDIR/x"'])
    one = need_of(s.run([cmd, "need", "gate"]).out)
    assert 2.8 < float(str(one["peak"])) < 3.3, f"3 MB written, peak {one}"
    assert (one["count"], one["cwd"], one["exit"]) == (1, str(s.root), 0), one

    inner = f"{cmd} run gate -- sh -c 'head -c 6000000 /dev/zero > \"$TMPDIR/x\"'"
    s.run([cmd, "run", "qc", "--", "sh", "-c", inner])
    qc = need_of(s.run([cmd, "need", "qc"]).out)
    assert float(str(qc["peak"])) > 5.6, f"its gate wrote 6 MB, qc peak {qc}"
    two = need_of(s.run([cmd, "need", "gate"]).out)
    assert two["count"] == 2, two
    assert 5.6 < float(str(two["peak"])) < 6.2, two

    # a worked example, in a state dir of its own: a recorded 4 MiB gate peak needs 5.0 MB
    s.env["XDG_STATE_HOME"] = str(s.root / "state-worked")
    huge(s, "gate", 4 << 20)
    worked = s.run([cmd, "need", "gate"]).out
    assert "need: 5.0 MB for a gate run (peak 4.0 MB + 25% margin;" in worked, worked


def refused(s: Scratch) -> None:
    f = world(s)
    cmd = memory_kit(s)
    began = s.root / "began"
    with (s.root / "out").open("w") as out:
        live = subprocess.Popen(
            [cmd, "run", "qc", "--", "sh", "-c", f'touch "{began}"; exec sleep 60'],
            env=s.env,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        dead = subprocess.Popen(
            [
                cmd,
                "run",
                "gate",
                "--",
                "sh",
                "-c",
                'head -c 2000000 /dev/zero > "$TMPDIR/x"; sleep 60',
            ],
            env=s.env,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    try:
        for _ in range(200):
            gates = [g for g in f.iterdir() if g.is_dir()] if f.exists() else []
            if began.exists() and gates and any((g / "x").exists() for g in gates):
                break
            time.sleep(0.05)
        time.sleep(0.3)  # x written whole
        os.killpg(dead.pid, signal.SIGKILL)
        dead.wait()
        (s.root / "beside").mkdir()
        (s.root / "beside" / "big").write_bytes(b"\0" * 5_000_000)
        huge(s, "gate")

        got = s.run([cmd, "need", "gate"], want=75).out
        df_line(got)
        n = need_of(got)
        assert (n["start"], n["cwd"]) == ("2026-12-06T00:00:00Z", "/elsewhere"), n
        assert re.search(
            r"^short: [0-9.]+ GB more free space needed; what holds it:$", got, re.MULTILINE
        )
        rows = got.split("factory roots, largest first:\n", 1)[-1].splitlines()
        assert re.match(r"^ +1\.9 MB  stale  gate  ", rows[0]), (
            f"want the killed root first:\n{got}"
        )
        assert re.match(r"^ +[0-9.]+ KB  live  qc  ", rows[1]), f"want the live root:\n{got}"
        beside = got.split(f"largest beside it in {s.root}:\n", 1)[-1].splitlines()
        assert beside[0].endswith(str(s.root / "beside")), got
        assert " 4.8 MB  " in beside[0], got

        t = time.monotonic()
        ran = s.run([cmd, "run", "gate", "--", "touch", str(s.root / "ran")], want=75)
        assert time.monotonic() - t < 30, "want the refusal at once"
        assert not (s.root / "ran").exists(), "refused, yet its command ran"
        assert "run gate: refused, the free space is below a gate run's need" in ran.err, ran
        assert "short: " in ran.err, ran
        assert str(s.root / "beside") in ran.err, ran
        df_line(ran.err.split("nothing run\n", 1)[1])
        s.run([cmd, "run", "qc", "--", "touch", str(s.root / "ran")])
        assert (s.root / "ran").exists(), "a qc run, no qc peak over the free space, never ran"
    finally:
        os.killpg(live.pid, signal.SIGTERM)
        live.wait()


MEMORY_BUDGET = """memory_wait_seconds = 2
agent_start_seconds = 30
[oom_score_adj]
run = 900
worker = 700
supervisor = 500
[memory_need]
run = 3145728
gate-select = 1048576
worker = 2097152
supervisor = 4194304
"""


def memory_kit(s: Scratch, budget: str = MEMORY_BUDGET) -> str:
    """A kit copy of what `need` reads (the command, herdr_scope.py, gate-budget.toml BUDGET,
    by default MEMORY_BUDGET's seeded defaults and a 2 s memory wait); its command's path."""
    k = s.root / "memory-kit"
    assets = k / ".agents" / "skills" / "herdr-comms" / "assets"
    assets.mkdir(parents=True)
    (k / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts" / "octo-feather-scratch", k / "scripts")
    shutil.copy2(ROOT / ".agents/skills/herdr-comms/assets/herdr_scope.py", assets)
    (k / "gate-budget.toml").write_text(budget)
    return str(k / "scripts" / "octo-feather-scratch")


def agent_line(s: Scratch, cmd: str, role: str, pane: str, peak: int) -> None:
    """An agent's line, as herdr-close records one (agent-peak), session s-N for pane w1:pN."""
    unit = f"octo-feather-agent-{pane}-0123abcd.scope"
    who = [f"--role={role}", "--class=worker", f"--pane={pane}", f"--session=s-{pane[4:]}"]
    s.run([cmd, "agent-peak", *who, f"--scope={unit}", f"--memory-peak={peak}", "--ended=close"])


def memory(s: Scratch) -> None:
    world(s)
    cmd = memory_kit(s)
    peaks = s.root / "state" / "octo-feather" / "scratch-peaks.jsonl"
    fresh = s.run([cmd, "need", "gate"]).out
    assert "need: 2.0 GB for a gate run (the default 2.0 GB: no gate run measured yet" in fresh
    assert (
        "memory: 3.0 MB for a gate run (the seeded default for a run, gate-budget.toml"
        f" [memory_need] run; no gate run with a memory peak in {peaks})"
    ) in fresh, fresh
    sel = s.run([cmd, "need", "gate-select"]).out
    assert (
        "memory: 1.0 MB for a gate-select run (the seeded default for a gate-select run,"
        " gate-budget.toml [memory_need] gate-select; no gate-select run with a memory peak in"
        f" {peaks})"
    ) in sel, sel
    worker = s.run([cmd, "need", "worker"]).out  # a class's key seeds agents, never a run
    assert "memory: 3.0 MB for a worker run (the seeded default for a run, " in worker, worker
    for role, n, cls in (
        ("implementer", "2.0 MB", "worker"),
        ("supervisor", "4.0 MB", "supervisor"),
    ):
        got = s.run([cmd, "need", "--role", role]).out.splitlines()[0]
        assert got == (
            f"memory: {n} for role {role} (the seeded default of its class {cls}, gate-budget.toml"
            f" [memory_need] {cls}; no {role} agent's peak in {peaks})"
        ), got

    huge(s, "gate", 1 << 20)  # line 1: a disk peak, no memory peak
    with peaks.open("a") as out:  # line 2: the PEAKS form with a memory peak
        line = {
            "kind": "gate",
            "start": "2026-12-08T01:00:00Z",
            "end": time.time(),
            "cwd": "/w",
            "pid": 2,
            "exit": 0,
            "peak": 2 << 20,
            "memory_peak": 4 << 20,
            "samples": 3,
            "parent": None,
        }
        out.write(json.dumps(line) + "\n")
    got = s.run([cmd, "need", "gate"]).out
    assert (
        "memory: 5.0 MB for a gate run (memory peak 4.0 MB + 25% margin; the largest of 1 gate"
        " run with a memory peak in the last 7 days: started 2026-12-08T01:00:00Z in /w, exit 0;"
        f" line 2 of {peaks})"
    ) in got, got
    assert "need: 2.5 MB for a gate run (peak 2.0 MB + 25% margin;" in got, got

    agent_line(s, cmd, "implementer", "w1:p1", 1 << 20)
    agent_line(s, cmd, "implementer", "w1:p2", 3 << 19)
    agent_line(s, cmd, "code-reviewer", "w1:p3", 900 << 20)
    got = s.run([cmd, "need", "--role", "implementer"]).out.splitlines()[0]
    assert re.fullmatch(
        r"memory: 2\.0 MB for role implementer \(the seeded default of its class worker,"
        r" gate-budget\.toml \[memory_need\] worker, its floor; over the recorded 1\.9 MB"
        r" \(memory peak 1\.5 MB \+ 25% margin; the median of 2 implementer agents in the last 7"
        r" days: pane w1:p2, session s-2, ended close at \S+Z; line 4 of"
        rf" {re.escape(str(peaks))}\)\)",
        got,
    ), got
    agent_line(s, cmd, "implementer", "w1:p4", 4 << 20)  # one outlier: not the need (#1683)
    got = s.run([cmd, "need", "--role", "implementer"]).out.splitlines()[0]
    assert re.fullmatch(
        r"memory: 2\.0 MB for role implementer \(the seeded default of its class worker,"
        r" gate-budget\.toml \[memory_need\] worker, its floor; over the recorded 1\.9 MB"
        r" \(memory peak 1\.5 MB \+ 25% margin; the median of 3 implementer agents in the last 7"
        r" days: pane w1:p2, session s-2, ended close at \S+Z; line 4 of"
        rf" {re.escape(str(peaks))}\)\)",
        got,
    ), got
    agent_line(s, cmd, "implementer", "w1:p5", 4 << 20)
    agent_line(s, cmd, "implementer", "w1:p6", 4 << 20)  # 3 of 5 now: the need
    got = s.run([cmd, "need", "--role", "implementer"]).out.splitlines()[0]
    assert re.fullmatch(
        r"memory: 5\.0 MB for role implementer \(memory peak 4\.0 MB \+ 25% margin; the"
        r" median of 5 implementer agents in the last 7 days: pane w1:p4, session s-4,"
        rf" ended close at \S+Z; line 6 of {re.escape(str(peaks))}\)",
        got,
    ), got
    assert (
        "for role supervisor (the seeded default"
        in s.run([cmd, "need", "--role", "supervisor"]).out
    )
    for bad in (["need"], ["need", "gate", "--role", "implementer"]):
        assert "KIND or --role ROLE" in s.run([cmd, *bad], want=2).err


def check_tests(s: Scratch) -> None:
    k, f = gate_world(s)
    e = gate_env(s, f)
    green = subprocess.run(
        ["just", "check-tests"],  # noqa: S607
        cwd=k,
        env=e,
        capture_output=True,
        text=True,
        check=False,
    )
    assert green.returncode == 0, (
        f"green gate: exit {green.returncode}\n{green.stdout}{green.stderr}"
    )
    measured = need_of(s.run([memory_kit(s), "need", "gate"], env=e).out)
    assert (measured["count"], measured["cwd"]) == (1, str(k)), measured
    huge(s, "gate")
    (s.root / "probe").write_text("")
    t = time.monotonic()
    red = subprocess.run(
        ["just", "check-tests"],  # noqa: S607
        cwd=k,
        env=e,
        capture_output=True,
        text=True,
        check=False,
    )
    out = red.stdout + red.stderr
    assert red.returncode == 75, f"want refused, exit 75: {red.returncode}\n{out}"
    assert time.monotonic() - t < 30, f"want the refusal at once\n{out}"
    assert "run gate: refused, the free space is below a gate run's need" in out, out
    df_line(out.split("nothing run\n", 1)[1])
    assert need_of(out)["cwd"] == "/elsewhere", out
    assert "short: " in out, out
    assert "largest beside it in " in out, out
    assert (s.root / "probe").read_text() == "", f"an item ran: {(s.root / 'probe').read_text()}"


def kinds(s: Scratch) -> None:
    (s.root / "user-mise").mkdir()
    k = kit_copy(s, leave=UNREAD)  # what its runs never read left out, pnpm stood in: CPU budget
    no_pnpm(s)
    e = gate_env(s, s.root / "factory")
    cmd = memory_kit(s)
    for run in (
        ["just", "check-tests", "tests/gate/test_gate.py::test_script[tests/b.sh]"],  # no recipe
        ["just", "fast"],  # the fast tier: its selection holds the static recipes
    ):
        p = subprocess.run(run, cwd=k, env=e, capture_output=True, text=True, check=False)
        assert p.returncode == 0, f"{run}: exit {p.returncode}\n{p.stdout}{p.stderr}"
    for kind in ("gate-select", "gate-fast"):
        got = need_of(s.run([cmd, "need", kind], env=e).out)
        assert (got["kind"], got["count"], got["cwd"]) == (kind, 1, str(k)), got
    full = s.run([cmd, "need", "gate"], env=e).out
    assert "need: 2.0 GB for a gate run (the default 2.0 GB: no gate run measured yet" in full, full


if __name__ == "__main__":
    main(follows, refused, memory, check_tests, kinds)
