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
`pane`, an idle agent of the testkit Herdr) receives one notice through the kit's own herdr-say,
the notice logged once in its state dir's scratch-memory.log as the wait's start, then the wait's
end (refused); a small run is admitted at once: no notice, no log line.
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
"""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import cast

from agent_scope import probe, scope_of, show, stop
from lane_stale import Factory
from run_scope import memory_line
from run_scope import world as scratch_world
from scratch_need import agent_line, memory_kit
from scratch_need import world as need_world
from testkit import ROOT, Scratch, main

HUGE = 1 << 50  # bytes: a memory peak no box holds
MIB = 1 << 20
SAY = ROOT / ".agents" / "skills" / "herdr-comms" / "assets" / "herdr-say"
HEAD = re.compile(
    r"available: (-?[0-9.]+) ([KMG]?B) = MemAvailable \(/proc/meminfo\) ([0-9.]+) ([KMG]?B) -"
    r" ([0-9.]+) ([KMG]?B) reserved by \d+ kit scopes? starting or running \(each max\(0, its need"
    r" - its memory\.current\)\):?"
)
WINDOW = 15  # the demo's start window, seconds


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
    (state(s) / "director.toml").write_text('pane = "w1:p9"\n')
    director = {"name": "director", "pane_id": "w1:p9", "workspace_id": "w1", "tab_id": "w1:t9"}
    herdr = Path(s.env["FAKE_HERDR"])
    (herdr / "agents.json").write_text(json.dumps({"w1:p9": director | {"agent_status": "idle"}}))
    (s.bin / "herdr-say").unlink(missing_ok=True)
    (s.bin / "herdr-say").symlink_to(SAY)  # the kit's own, before any herdr-say the box installed

    def told() -> list[str]:
        """What the director's pane received (the testkit Herdr's prompts, PANE<TAB>TEXT)."""
        got = herdr / "prompts"
        lines = got.read_text().splitlines() if got.exists() else []
        return [x.split("\t", 1)[1] for x in lines if x.startswith("w1:p9\t")]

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
    assert re.search(rf"a {kind} run in \S+ \(pid \d+\): waits for memory, up to 2 s \(", err), err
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
    assert len(calls) == 1, calls
    assert re.match(
        rf"octo-feather-scratch: a {kind} run in \S+ \(pid \d+\) waits for"
        r" memory, up to 2 s, then is refused: need [0-9.]+ GB \(memory peak .*\); available",
        calls[0],
    ), calls
    log = (state(s) / "scratch-memory.log").read_text().splitlines()
    assert len(log) == 2, log  # the wait's start, then its end
    assert re.fullmatch(
        rf"\S+Z memory: octo-feather-scratch: a {kind} run in .+ \(told w1:p9\)", log[0]
    )
    assert re.fullmatch(
        rf"\S+Z memory: octo-feather-scratch: a {kind} run in .+ \(pid \d+\) ended its wait:"
        r" refused after [2-9]s",
        log[1],
    ), log

    unit = test_unit()
    try:
        ok = s.run(scoped(unit, cmd, "run", "small", "--", "touch", str(s.root / "ok")))
    finally:
        stop(f"/{unit}")
    assert (s.root / "ok").exists(), "a small run, admitted at once, never ran"
    assert "waits for memory" not in ok.err, ok.err
    assert len(told()) == 1, "the director told of a start admitted at once"
    assert len((state(s) / "scratch-memory.log").read_text().splitlines()) == 2
    show(f"director w1:p9 received: {calls[0]}\nlogged: {log[0]}")


def reckoned(s: Scratch) -> None:
    need_world(s)
    cmd = memory_kit(s)
    memory_line(s, "hold", 400 * MIB)
    agent_line(s, cmd, "implementer", "w1:p8", 400 * MIB)
    k = s.root / "kernel"
    k.mkdir()
    (k / "meminfo").write_text(f"MemAvailable:   {1200 * 1024} kB\n")
    run = k / "cgroup" / "user.slice" / "octo-feather-run-hold-0123abcd.scope"
    agent = k / "cgroup" / "user.slice" / "octo-feather-agent-w1:p7-89abcdef.scope"
    other = k / "cgroup" / "user.slice" / "session-1.scope"
    for d, current in ((run, 100 * MIB), (agent, 50 * MIB), (other, 1024 * MIB)):
        d.mkdir(parents=True)
        (d / "memory.current").write_text(f"{current}\n")
    for attr, v in (("role", "implementer"), ("name", "implementer-a")):
        os.setxattr(agent, f"user.octo-feather.{attr}", v.encode())
    bind = (
        'mount --bind "$1/meminfo" /proc/meminfo && mount --bind "$1/cgroup" /sys/fs/cgroup'
        ' && shift && exec "$@"'
    )
    unshare = shutil.which("unshare", path="/usr/bin:/bin") or "unshare"
    need = [unshare, "-Urm", "sh", "-c", bind, "sh", str(k), cmd, "need", "--role", "implementer"]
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
        "short: 150.0 MB more available memory needed; a spawn of role implementer would wait up"
        " to 2 s (gate-budget.toml memory_wait_seconds), then refuse"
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
    assert "waits for memory, up to 2 s" in ran.err, ran.err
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


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(demo, reckoned, refused, nested, hand_made, spawn_refused, covered, elsewhere)
