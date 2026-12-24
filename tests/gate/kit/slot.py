"""The heavy-run and eval slots (#668; owner ruling #660 2026-11-06), through the commands: the
gate's plugin as `just check-tests` loads it (`python -m pytest -p tests.gate.heavy_slot`) over a
scratch suite of 30 or 31 items (end-to-end by pytest's e2e marker, so no run of it is the fast
tier's: quality #recipes-static-first), octo-feather-slot (grant, status) and octo-feather-qa, as an
implementer of lane gh7 (its pane in gh7's space, its parent gh7's supervisor) or the director,
with a scratch XDG_STATE_HOME holding the box's slot files and the session's lane records.

refused: a 31-item run without gh7's grant, gh8 holding it, stops before any item runs, naming
its count, the threshold, the current holder (gh8) and gh7's place in the queue, gh7 queued once
(quality #recipes-static-first, #1326); 30 items need none, and neither does a run outside a
Herdr agent; a non-director's grant is refused. granted: with gh7's grant the run holds the slot
(status names its run) while a nested 31-item run under it is not refused, a second concurrent
one is, and qa takes its own eval slot, free, at once for gh7, then runs beside it.
self_asked (quality #acceptance-slot-self-grant, #acceptance-slot-self-queue): through the kit's
`just test` over a suite with one green static check (the gate's node id) and 31 items, gh7's
implementer, no grant, the slot free and nobody queued: its run says the slot was granted to gh7
at once and runs its tests. While gh7's run holds it, gh8's implementer's run stops after its
green static check (exit 75, no other item run) saying gh8 queued and its place, which status
shows as its one entry; gh8's supervisor is told the place, the director's pane nothing.
self_grant_ends (quality #acceptance-slot-self-grant-ends, #1327): through `just test`, gh7's
implementer's run, granted at once, ends red; once its hold is gone (the grace 0, so no wall
clock) gh8's implementer's run is granted the slot at once and runs its tests; nobody told. The
grace's own timing and the killed hold: tests/gate/kit/test_slot_queue.py's self_grant_ends.
self_handed (#1594, #1658): gh7's run under the director's grant has ended and its grace run out
(grace 0 on the next check: no wall clock), nobody queued, so it keeps the slot its bound; gh8's
implementer's run, no grant, queues gh8 and its own settle passes the slot to gh8: that run holds
it in the same call (held, exit 0), never refused for it.
grant_ends (#1412): a director's grant, its run's follow-up inside the bound kept, ends at a
status a bound after its last run, KIND.log naming why, nobody told; the next lane's run is granted
at once. unused_alone and unused_running (#1858), on the clock's stand-in (testkit.clock): a
director's grant no run started under, the queue empty, is kept inside the bound and ended by a
status at the bound, KIND.log naming why, nobody told; one whose run holds it is kept past it.
readers_wait (#1401): status, a hold's nested check and post-merge's wait on live runs read the
slot's lock only under its files lock, so a take's flock is never refused by their look (its
docstring).
sandboxed: a 31-item run inside the qc sandbox (a `just qc` demo, as qa runs its cases there)
from that same ungranted agent runs.

The queue (owner ruling 2026-11-14 #906, #976), herdr-say a stand-in first on PATH recording each
message (testkit/argv_recorder.sh), the grace shortened through OCTO_FEATHER_SLOT_GRACE:
queued: queue is the director's and checks its lane; gh8 queued once onto gh7's full heavy slot,
status lists it; nothing passes before a run started under gh7's grant, nor while its run holds
past the grace; after the run ends and the grace passes gh8 holds it, off the queue, and its
supervisor was told, the director not (#1327). queue_free: queued onto a free kind, granted
at once and told. The hand-over's follow_up and regranted: in-process,
tests/gate/kit/test_slot_queue.py.
back_to_back (quality #recipes-static-first, #1113, #1163): two gates of gh7 through the plugin,
one after the other on a grace of WAIT_S, gh8 queued, so no check passes the slot while a gate
starts. The grace is shown over by a check whose own grace is 0 (OCTO_FEATHER_SLOT_GRACE in its
env: octo-feather-slot --help, the grace), never by a sleep: during the second gate's static
check a grace-0 status still shows gh7 holding (its second gate took its slot before it, `hold
--if-granted`), its run holding the lock, gh8 queued, nobody told; after it ends a status at the
long grace, once heavy's own run line says none, keeps gh7, and a grace-0 settle hands to gh8
and tells it, the director not.

Compatibility with the reader every unmerged worktree on the box still runs against the one slots
dir: main's octo-feather-slot at 53dacfca (gh906's base, the last commit before the queue), its
text from `git show` (CI checks out full history) written as a scratch kit's command (beside it a
link to octo-feather-state; no gate-budget.toml, so its defaults, the same counts). old_reads_new:
after the queue's commands (queue, hold, release, settle, hand-over) the old command's status names
the holder and the run holding it, and its revoke and grant succeed. new_reads_old: the old
command's grants read by the new; a queued lane the old command grants leaves the queue at the
check; a grant the old command revoked is not brought back; one it made again is a fresh grant,
no earlier run's end inherited, so nothing passes."""

from __future__ import annotations

import fcntl
import functools
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import IO, TYPE_CHECKING

from testkit import ROOT, Scratch, clock, kit, main, pnpm_store, tool_homes
from testkit.qc import qc, target
from testkit.realcase import GH1249, REALCASE, RealCase, recorded

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

SLOT = kit("octo-feather-slot")
REFUSED = 75
LANES = {"gh7": "w9:p1", "gh8": "w8:p1", "gh6": "w6:p1"}
DIRECTOR = {"OCTO_FEATHER_ROLE": "director", "HERDR_PANE_ID": "w1:p1"}
# An implementer of lane gh7: its own pane in gh7's space, its parent gh7's supervisor.
AGENT = {
    "OCTO_FEATHER_ROLE": "implementer",
    "HERDR_PANE_ID": "w9:p3",
    "OCTO_FEATHER_PARENT": "w9:p1",
    "HERDR_WORKSPACE_ID": "w9",
}
PANE = (*AGENT, "HERDR_SESSION", "OCTO_FEATHER_SPEND_SPACE")
WAIT_S = 60
BOUND = 30  # the bound's checks a scenario starts outlive it this long at most
# The stand-in herdr-say (Herdr, a system the kit does not own): one record per call, as
# testkit/argv_recorder.sh's (NUL-terminated fields, then a newline), its name, the Herdr session
# it was sent in (HERDR_SESSION, or default), then its argv.
SAY = """#!/bin/sh
printf '%s\\0' herdr-say "${HERDR_SESSION:-default}" "$@" >>"$ARGV_LOG"
echo >>"$ARGV_LOG"
"""
# One item of the granted run: a nested 31-item run under it, then it waits for the scenario.
HOLD = """import os, subprocess, sys, time
from pathlib import Path

def test_hold():
    inner = subprocess.run([sys.executable, *{inner!r}], capture_output=True, text=True)
    Path({nested!r}).write_text(f"{{inner.returncode}}\\n{{inner.stdout}}")
    Path({ready!r}).touch()
    end = time.time() + {wait}
    while not Path({done!r}).exists():
        assert time.time() < end, "the scenario never said done"
        time.sleep(0.1)
"""


def gate(workers: int) -> list[str]:
    """The gate's pytest with the plugin, as check-tests runs it, on WORKERS xdist workers."""
    return [sys.executable, "-m", "pytest", "-q", "-p", "tests.gate.heavy_slot", "-n", str(workers)]


def suite(s: Scratch, name: str, n: int, extra: str = "", *, trend: bool = False) -> Path:
    """S's suite NAME: N trivial items, plus EXTRA as one more test file; with TREND, the gate's
    runner (tests/gate/conftest.py, copyable unchanged) and its junit xml, so a run that reaches
    its session's end writes its trend line."""
    d = s.root / name
    d.mkdir()
    junit = " --junitxml=junit.xml" if trend else ""
    (d / "pytest.ini").write_text(f"[pytest]\naddopts = -p no:cacheprovider{junit}\n")
    if trend:
        shutil.copy(ROOT / "tests" / "gate" / "conftest.py", d)
    many = (
        "import pytest\n@pytest.mark.e2e\n"
        f"@pytest.mark.parametrize('n', range({n}))\ndef test_n(n): pass\n"
    )
    (d / "test_many.py").write_text(many)
    if extra:
        (d / "test_extra.py").write_text(extra)
    return d


def world(s: Scratch) -> None:
    """The scratch box: its state dir, gh7's and gh8's lane records, the kit importable."""
    lanes = s.root / "state" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True)
    for lane, sup in LANES.items():
        (lanes / f"{lane}.toml").write_text(f'supervisor = "{sup}"\n')
    (lanes.parent / "director.toml").write_text('pane = "w1:p1"\n')
    (s.bin / "herdr-say").write_text(SAY)
    (s.bin / "herdr-say").chmod(0o755)
    s.env = {k: v for k, v in s.env.items() if k not in PANE}
    s.env |= {"XDG_STATE_HOME": str(s.root / "state"), "PYTHONPATH": str(ROOT)}
    s.env |= {"ARGV_LOG": str(s.root / "said"), "OCTO_FEATHER_SLOT_GRACE": "0"}
    s.env |= {"OCTO_FEATHER_SLOT_BOUND": str(BOUND)}


def run_gate(s: Scratch, d: Path, *, want: int, env: dict[str, str], workers: int = 2) -> str:
    ran = s.run(gate(workers), cwd=d, want=want, env=env)
    return ran.out + ran.err


def refused(s: Scratch) -> None:
    world(s)
    no = s.run([SLOT, "grant", "gh7", "--kind", "heavy"], want=77, env=AGENT)
    assert "grant is the director's" in no.err, no.err
    s.run([SLOT, "grant", "gh8", "--kind", "heavy"], env=DIRECTOR)
    big = suite(s, "big", 31, trend=True)
    trend = s.root / "state" / "octo-feather" / "check-runs.jsonl"
    for workers in (0, 2):
        out = run_gate(s, big, want=REFUSED, env=AGENT, workers=workers)
        for want in (
            "refused, nothing ran: this heavy run selects 31 items, over heavy_items 30",
            "lane gh7 holds no heavy grant; current holder: gh8 (granted ",
            "lane gh7 queued for the heavy slot, position 1, by self w9:p3"
            if workers == 0
            else "lane gh7 already queued for the heavy slot, position 1, nothing changed",
        ):
            assert want in out, out
        assert "ask the director" not in out, out
        assert "passed" not in out, out
        assert not trend.exists(), "a refused run wrote a trend line"
        assert not (big / "junit.xml").exists(), "a refused run wrote its junit xml"
    assert "31 passed" in run_gate(s, big, want=0, env={})  # outside a Herdr agent
    assert len(trend.read_text().splitlines()) == 1, "the run that ran wrote no trend line"
    small = run_gate(s, suite(s, "small", 30), want=0, env=AGENT)
    assert "heavy slot: free: 30 items" in small, small
    assert "30 passed" in small, small


def granted(s: Scratch) -> None:
    world(s)
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    inner = suite(s, "inner", 31)
    files = {f: str(s.root / f) for f in ("nested", "ready", "done")}
    hold = HOLD.format(inner=[*gate(0)[1:], str(inner)], wait=WAIT_S, **files)
    outer = suite(s, "outer", 30, hold)
    env = {**s.env, **AGENT}
    with subprocess.Popen(gate(2), cwd=outer, env=env, stdout=subprocess.PIPE, text=True) as p:
        try:
            end = time.time() + WAIT_S
            while not Path(files["ready"]).exists():
                assert p.poll() is None, f"the outer run ended: {p.communicate()[0]}"
                assert time.time() < end, "the outer run never got ready"
                time.sleep(0.1)
            nested = Path(files["nested"]).read_text()
            assert nested.startswith("0\n"), nested
            assert "heavy slot: nested: under the heavy run pid " in nested, nested
            st = s.run([SLOT, "status"]).out
            assert f"run holding it now: pid {p.pid} of lane gh7 since " in st, st
            assert "holder: gh7 (granted " in st, st
            second = run_gate(s, suite(s, "second", 31), want=REFUSED, env=AGENT, workers=0)
            assert "lane gh7 holds the heavy grant, but every heavy slot is held now" in second
            assert f"by a run: pid {p.pid} of lane gh7" in second, second
            qa = [kit("octo-feather-qa"), "--suite", "no-such-suite"]
            ok = s.run(qa, want=64, env=AGENT)  # past the slot: the unknown suite
            assert "qa: eval slot: held: the eval slot for lane gh7" in ok.out, ok.out
            assert "(granted at once: the eval slot free, queue empty)" in ok.out, ok.out
            assert "no suite no-such-suite" in ok.err, ok.err
        finally:
            Path(files["done"]).touch()
        out = p.communicate(timeout=WAIT_S)[0]
    assert p.returncode == 0, out
    assert "heavy slot: held: the heavy slot for lane gh7" in out, out
    assert "31 passed" in out, out
    assert "run holding it now: none" in s.run([SLOT, "status"]).out


def user_mise_gate(s: Scratch) -> None:
    """`just check-user-mise` (tests/user-mise.sh --gate) in the fixture's pane: the run takes the
    heavy slot in the caller's env and lane, so with the slot free it is granted to gh7 at once and
    holds it, and the gate in the fixture's pane runs nested under it."""
    world(s)
    s.env |= tool_homes() | {"npm_config_store_dir": pnpm_store()}
    big = str(suite(s, "big", 31))
    cmd = [str(ROOT / "tests" / "user-mise.sh"), "--gate", big]
    ran = s.run(cmd, env=AGENT)
    out = ran.out + ran.err
    for want in (
        "user-mise: heavy slot: held: the heavy slot for lane gh7, run pid ",
        "(granted at once: the heavy slot free, queue empty)",
        "heavy slot: nested: under the heavy run pid ",
        "31 passed",
    ):
        assert want in out, out


QC_TOML = """format = 1
[entry]
command = "true"
[services]
[fixture]
[values]
[demo."demo#acceptance-a"]
command = "{cmd}"
covers = ["src/a"]
tests = ["tests/a.sh"]
"""


def sandboxed(s: Scratch) -> None:
    world(s)
    run = (
        f"out=$(PYTHONPATH={ROOT} {' '.join(gate(0))} big) && echo $out | grep -q '31 passed' "
        "&& echo $out | grep -q 'heavy slot: free: outside a Herdr agent'"
    )
    files = {"qc.toml": QC_TOML.format(cmd=run)}
    many = (
        "import pytest\n@pytest.mark.e2e\n"
        "@pytest.mark.parametrize('n', range(31))\ndef test_n(n): pass\n"
    )
    files |= {"big/pytest.ini": "[pytest]\naddopts = -p no:cacheprovider\n"}
    files |= {"big/test_many.py": many}
    target(s, files)
    ran = qc(s, s.root / "repo", "5", "acceptance-a", want=0, env={**AGENT, **tool_homes()})
    assert "PASS acceptance-a" in ran.out, ran.out


GRACE = 2
TOLD = (
    "octo-feather-slot: the heavy slot is granted to lane gh8 until {until} (lane gh7's run "
    f"ended, no run within the {GRACE} s grace); run your heavy run now."
)


def records(s: Scratch) -> list[list[str]]:
    """Each herdr-say call's record (SAY), in order."""
    log = s.root / "said"
    recs = log.read_text().split("\0\n") if log.exists() else []
    return [r.split("\0") for r in recs if r]


def said(s: Scratch) -> list[list[str]]:
    """Each herdr-say call's arguments, in order."""
    return [r[2:] for r in records(s)]


def said_n(s: Scratch, n: int, still: float = 0.0) -> list[list[str]]:
    """The herdr-say calls, once N were made (within WAIT_S) and STILL seconds more passed, so a
    call past the N shows."""
    stop = time.time() + WAIT_S
    while len(said(s)) < n and time.time() < stop:
        time.sleep(0.2)
    time.sleep(still)
    return said(s)


# An implementer of lane gh8, as AGENT is of gh7.
AGENT8 = {**AGENT, "HERDR_PANE_ID": "w8:p3", "OCTO_FEATHER_PARENT": "w8:p1"}
AGENT8["HERDR_WORKSPACE_ID"] = "w8"


def settled(root: Path) -> None:
    """End each detached `octo-feather-slot settle` this scenario's slot started (its output a
    KIND.settle.log under ROOT, octo-feather-slot --help, the trigger) and wait until it is gone: a
    scenario ends its own settle, as the slot keeps detaching it. No /proc (macOS): none to find."""
    import contextlib  # noqa: PLC0415 (only at a scenario's end)
    import signal  # noqa: PLC0415

    mine: list[int] = []
    for d in Path("/proc").glob("[0-9]*"):
        with contextlib.suppress(OSError):
            out = str((d / "fd" / "1").readlink())
            if out.startswith(f"{root.resolve()}/") and out.endswith(".settle.log"):
                mine.append(int(d.name))
    for pid in mine:
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGTERM)

    def alive(pid: int) -> bool:  # a zombie has ended: its parent's to reap
        try:
            return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            return False

    stop = time.time() + 10
    while time.time() < stop and any(alive(p) for p in mine):
        time.sleep(0.05)


def settles(scenario: Callable[..., None]) -> Callable[..., None]:
    """SCENARIO, then its detached settles ended (settled), whatever its outcome."""

    @functools.wraps(scenario)
    def run(s: Scratch, *args: str) -> None:
        try:
            scenario(s, *args)
        finally:
            settled(s.root)

    return run


def holding(
    s: Scratch, lane: str = "gh7", env: dict[str, str] | None = None
) -> subprocess.Popen[str]:
    """A 31-item heavy run of LANE's implementer (gh7 or gh8), held by `hold` until its stdin
    closes; ENV over the scratch's."""
    cmd = [SLOT, "hold", "--kind", "heavy", "--items", "31"]
    env = {**s.env, **(AGENT8 if lane == "gh8" else AGENT), **(env or {})}
    p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    assert p.stdout is not None
    line = p.stdout.readline()
    assert line.startswith(f"held: the heavy slot for lane {lane}"), line
    return p


def end(p: subprocess.Popen[str]) -> None:
    assert p.stdin is not None
    p.stdin.close()
    assert p.wait(timeout=WAIT_S) == 0


def section(s: Scratch, kind: str = "heavy") -> list[str]:
    """KIND's holder, run and queue lines of `octo-feather-slot status`."""
    lines = s.run([SLOT, "status"]).out.splitlines()
    at = next(i for i, ln in enumerate(lines) if ln.startswith(f"{kind} ("))
    return lines[at + 1 : at + 4]


def holder(s: Scratch, kind: str = "heavy") -> str:
    """KIND's holder line and queue line of `octo-feather-slot status`."""
    return "\n".join(ln for ln in section(s, kind) if "holder:" in ln or "queue:" in ln)


def passed(s: Scratch, lane: str = "gh8") -> str:
    """The heavy holder and queue once LANE holds it (within WAIT_S)."""
    stop = time.time() + WAIT_S
    while f"holder: {lane} (granted " not in (st := holder(s)):
        assert time.time() < stop, f"the slot never passed to {lane}: {st}"
        time.sleep(0.2)
    return st


def until(st: str) -> str:
    """The expiry in a status holder line ST."""
    return st.split(", expires ", 1)[1].split(")", 1)[0]


def sent(pane: str, msg: str) -> list[str]:
    """A herdr-say call's arguments: MSG to PANE."""
    return ["--timeout", "60", pane, msg]


def granted_to(lane: str, kind: str, expires: str, why: str) -> str:
    return (
        f"octo-feather-slot: the {kind} slot is granted to lane {lane} until {expires} ({why}); "
        f"run your {kind} run now."
    )


def queued(s: Scratch) -> None:
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": str(GRACE)}
    no = s.run([SLOT, "queue", "gh8", "--kind", "heavy"], want=77, env=AGENT)
    assert "queue is the director's" in no.err, no.err
    gone = s.run([SLOT, "queue", "gh9", "--kind", "heavy"], want=64, env=DIRECTOR)
    assert "no lane gh9 in " in gone.err, gone.err
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    q = s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR).out
    assert q == "queued: lane gh8 for the heavy slot, position 1", q
    again = s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR).out
    assert again == "gh8 is already queued for the heavy slot, position 1; nothing changed", again
    st = holder(s)
    assert "holder: gh7 (granted " in st, st
    assert "  queue: 1. gh8 (queued " in st, st
    assert " by w1:p1)" in st, st
    s.run([SLOT, "settle", "--kind", "heavy"])  # no run yet under gh7's grant: nothing passes
    p = holding(s)
    time.sleep(GRACE + 1)
    s.run([SLOT, "settle", "--kind", "heavy"])  # its run holds the lock past the grace
    assert "holder: gh7 (granted " in holder(s), holder(s)
    assert said(s) == [], said(s)
    end(p)
    st = passed(s)
    assert "  queue: none" in st, st
    until = st.split(", expires ", 1)[1].split(")", 1)[0]
    want = [["--timeout", "60", "w8:p1", TOLD.format(until=until)]]  # the director: none (#1327)
    stop = time.time() + WAIT_S
    while len(said(s)) < len(want) and time.time() < stop:
        time.sleep(0.2)
    time.sleep(0.5)  # nothing more follows
    assert said(s) == want, said(s)


def queue_free(s: Scratch) -> None:
    world(s)
    got = s.run([SLOT, "queue", "gh8", "--kind", "eval"], env=DIRECTOR).out
    assert got.startswith("granted: eval slot to lane gh8 (granted "), got
    until = got.split(", expires ", 1)[1].split(")", 1)[0]
    told = (
        f"octo-feather-slot: the eval slot is granted to lane gh8 until {until} (queued onto a "
        "free slot); run your eval run now."
    )
    assert said(s) == [["--timeout", "60", "w8:p1", told]], said(s)
    st = holder(s, "eval")
    assert "holder: gh8 (granted " in st, st
    assert "  queue: none" in st, st


OLD = "53dacfca"


def old_slot(s: Scratch) -> str:
    """Main's octo-feather-slot at OLD, as a scratch kit's command."""
    scripts = s.root / "oldkit" / "scripts"
    scripts.mkdir(parents=True)
    show = ["git", "-C", str(ROOT), "show", f"{OLD}:scripts/octo-feather-slot"]
    text = subprocess.run(show, capture_output=True, text=True, check=True).stdout
    (scripts / "octo-feather-slot").write_text(text)
    (scripts / "octo-feather-slot").chmod(0o755)
    (scripts / "octo-feather-state").symlink_to(ROOT / "scripts" / "octo-feather-state")
    return str(scripts / "octo-feather-slot")


def old_reads_new(s: Scratch) -> None:
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": "3"}
    old = old_slot(s)
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    p = holding(s)
    st = s.run([old, "status"]).out
    assert "holder: gh7 (granted " in st, st
    assert f"run holding it now: pid {os.getpid()} of lane gh7" in st, st
    end(p)
    st = s.run([old, "status"]).out
    assert "holder: gh7 (granted " in st, st  # the run's end, written where the old never reads
    passed(s)
    st = s.run([old, "status"]).out
    assert "holder: gh8 (granted " in st, st
    s.run([SLOT, "settle", "--kind", "heavy"])
    assert "holder: gh8 (granted " in s.run([old, "status"]).out
    s.run([old, "revoke", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([old, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    st = s.run([old, "status"]).out
    assert "holder: gh7 (granted " in st, st
    assert "gh8" not in st, st
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "revoke", "gh7", "--kind", "heavy"], env=DIRECTOR)  # a free slot in its grace
    assert "holder: none" in s.run([old, "status"]).out
    s.run([old, "grant", "gh6", "--kind", "heavy"], env=DIRECTOR)
    assert "holder: gh6 (granted " in s.run([old, "status"]).out
    time.sleep(2.2)  # past gh6's bound below
    s.run([SLOT, "settle", "--kind", "heavy"], env={"OCTO_FEATHER_SLOT_BOUND": "1"})  # passed over
    st = s.run([old, "status"]).out
    assert "holder: gh8 (granted " in st, st
    assert " by queue, " in st, st
    s.run([old, "revoke", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([old, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    assert "holder: gh7 (granted " in s.run([old, "status"]).out


def new_reads_old(s: Scratch) -> None:
    world(s)
    grace = 3
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": str(grace)}
    old = old_slot(s)
    s.run([old, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    st = holder(s)
    assert "holder: gh7 (granted " in st, st
    assert "  queue: 1. gh8 (queued " in st, st
    s.run([old, "revoke", "gh7", "--kind", "heavy"], env=DIRECTOR)  # the queued lane, by hand
    s.run([old, "grant", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "settle", "--kind", "heavy"])
    st = holder(s)
    assert "holder: gh8 (granted " in st, st
    assert "  queue: none" in st, st
    s.run([old, "revoke", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([old, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s))  # a run ended under gh7's grant
    s.run([old, "revoke", "gh7", "--kind", "heavy"], env=DIRECTOR)
    time.sleep(1.1)  # a grant made again: a new since; inside the grace
    s.run([old, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    time.sleep(grace + 0.5)  # the release's own check has run
    s.run([SLOT, "settle", "--kind", "heavy"])
    st = holder(s)
    assert "holder: gh7 (granted " in st, st  # a fresh grant: no earlier run's end inherited
    assert "  queue: 1. gh8 (queued " in st, st
    s.run([old, "revoke", "gh7", "--kind", "heavy"], env=DIRECTOR)  # a free slot, seen by a check
    s.run([SLOT, "settle", "--kind", "heavy"])
    st = s.run([SLOT, "status"]).out
    assert "holder: none" in st, st
    assert f"to the queue's head after the {grace} s grace" in st, st
    s.run([old, "grant", "gh6", "--kind", "heavy"], env=DIRECTOR)  # inside the grace: it wins
    time.sleep(grace + 0.5)
    s.run([SLOT, "settle", "--kind", "heavy"])
    st = holder(s)
    assert "holder: gh6 (granted " in st, st
    assert "  queue: 1. gh8 (queued " in st, st
    assert said(s) == [], said(s)
    s.run([old, "revoke", "gh6", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "status"])  # first seen free: the grace starts
    st = passed(s)
    why = f"the slot free for the {grace} s grace"
    want = [sent("w8:p1", granted_to("gh8", "heavy", until(st), why))]  # the director: none
    assert said_n(s, 1, still=1.0) == want, said(s)


def passed_over(s: Scratch) -> None:
    world(s)
    bound = 3
    s.env |= {"OCTO_FEATHER_SLOT_BOUND": str(bound)}
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    st = holder(s)
    assert "holder: gh7 (granted " in st, st  # inside the bound
    t0 = time.time()
    st = passed(s)
    assert time.time() - t0 >= bound - 2, "passed over before the bound"
    assert "holder: gh8 (granted " in st, st
    assert " by queue, " in st, st
    assert "  queue: none" in st, st
    over = f"lane gh7 started no heavy run within the {bound} s bound"
    told_over = (
        f"octo-feather-slot: lane gh7's heavy grant passed to lane gh8: no heavy run started under "
        f"it within the {bound} s bound; your lane's next heavy run queues it again."
    )
    moved = (
        f"octo-feather-slot: heavy slot passed over lane gh7 (no run within the {bound} s bound) "
        "to lane gh8; queue left: none."
    )
    want = [
        sent("w8:p1", granted_to("gh8", "heavy", until(st), over)),
        sent("w9:p1", told_over),
        sent("w1:p1", moved),
    ]
    assert said_n(s, 3) == want, said(s)


def at(s: Scratch, now: str) -> None:
    """Every command S runs from now on reading NOW as the time, exactly (testkit.clock)."""
    clock(s, now)
    s.env["TESTKIT_NOW_FROZEN"] = "1"


def unused_alone(s: Scratch) -> None:
    """A director's grant no run starts under, the queue empty (#1858, the case seen in #1816):
    inside the bound it is kept; a status past the bound shows the slot free and the slot log's
    line why, nobody told."""
    world(s)  # the bound BOUND
    at(s, "2027-01-15T08:00:00Z")
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    at(s, f"2027-01-15T08:00:{BOUND - 1}Z")  # inside the bound
    assert "holder: gh7 (granted 2027-01-15T08:00:00Z by w1:p1, " in holder(s), holder(s)
    at(s, f"2027-01-15T08:00:{BOUND}Z")  # the bound reached
    heavy = s.run([SLOT, "status"]).out.split("\neval (", 1)[0].splitlines()
    assert heavy[0].endswith(f"; no-run bound {BOUND} s):"), heavy
    assert "  holder: none" in heavy, heavy
    assert heavy[-1] == (
        f"  last: 2027-01-15T08:00:{BOUND}Z heavy: lane gh7's grant by w1:p1 ended (no run "
        f"started under it within the {BOUND} s bound)"
    ), heavy
    assert said(s) == [], said(s)


def unused_running(s: Scratch) -> None:
    """A director's grant whose run holds it now, past the bound, the queue empty: kept (#1858)."""
    world(s)
    at(s, "2027-01-15T08:00:00Z")
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    p = holding(s)
    try:
        at(s, "2027-01-15T09:00:00Z")  # an hour past the bound, the run live
        st = section(s)
        assert "  holder: gh7 (granted 2027-01-15T08:00:00Z by w1:p1, " in st[0], st
        assert st[1].startswith("  run holding it now: pid "), st
    finally:
        end(p)
    assert said(s) == [], said(s)


def revoked(s: Scratch) -> None:
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": str(GRACE)}
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh6", "--kind", "heavy"], env=DIRECTOR)
    out = s.run([SLOT, "revoke", "gh6", "--kind", "heavy"], env=DIRECTOR).out
    assert out == "gh6 held no heavy grant\ndequeued: lane gh6 off the heavy queue", out
    out = s.run([SLOT, "revoke", "gh7", "--kind", "heavy"], env=DIRECTOR).out
    assert out.startswith("revoked: heavy slot of lane gh7\n"), out
    t0 = time.time()
    st = s.run([SLOT, "status"]).out
    assert "  holder: none" in st, st  # gh7 gone from grants and queue; gh8 not yet granted
    assert "  queue: 1. gh8 (queued " in st, st
    assert "gh7" not in st, st
    assert "gh6" not in st, st
    assert f"to the queue's head after the {GRACE} s grace" in st, st
    st = passed(s)
    assert time.time() - t0 >= GRACE - 1, "granted before the grace"
    assert "  queue: none" in st, st
    why = f"the slot free for the {GRACE} s grace"
    want = [sent("w8:p1", granted_to("gh8", "heavy", until(st), why))]  # the director: none
    assert said_n(s, 1, still=1.0) == want, said(s)
    s.run([SLOT, "queue", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "revoke", "gh8", "--kind", "heavy"], env=DIRECTOR)
    out = s.run([SLOT, "grant", "gh6", "--kind", "heavy"], env=DIRECTOR).out  # inside the grace
    assert out.startswith("granted: heavy slot to lane gh6 "), out
    time.sleep(GRACE + 1)
    s.run([SLOT, "settle", "--kind", "heavy"])
    st = holder(s)
    assert "holder: gh6 (granted " in st, st  # the director's choice kept
    assert "  queue: 1. gh7 (queued " in st, st
    assert len(said(s)) == 1, said(s)


def queued_late(s: Scratch) -> None:
    """A lane queued after its holder's run ended a grace ago gets the slot at once; a hand-over
    whose check has not fired (its grace long) is made by the next command, a status."""
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": "1"}
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s))
    time.sleep(1.5)
    q = s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    assert q.out == "queued: lane gh8 for the heavy slot, position 1", q.out
    assert "settle heavy: passed from lane gh7 to lane gh8" in q.err, q.err
    assert "holder: gh8 (granted " in s.run([old_slot(s), "status"]).out  # it settles nothing
    s.run([SLOT, "queue", "gh7", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s, "gh8", {"OCTO_FEATHER_SLOT_GRACE": str(WAIT_S)}))  # its check far off
    time.sleep(1.5)
    st = holder(s)  # the status settles it first
    assert "holder: gh7 (granted " in st, st
    assert "  queue: none" in st, st


# A static check (its node id the gate's, tests/gate/heavy_slot.py's STATIC) that says it started,
# then runs until the scenario says done.
STATIC = """import time
from pathlib import Path

import pytest

@pytest.mark.parametrize("name", ["slow"])
def test_recipe(name):
    Path({ready!r}).touch()
    end = time.time() + {wait}
    while not Path({done!r}).exists():
        assert time.time() < end, "the scenario never said done"
        time.sleep(0.1)
"""


def unheld(s: Scratch) -> str:
    """The heavy holder and queue once no run holds the heavy slot (within WAIT_S): a run's end
    is recorded before its lock is freed, so it is recorded then."""
    stop = time.time() + WAIT_S
    while "  run holding it now: none" not in (heavy := section(s)):
        assert time.time() < stop, "the run's heavy hold never ended: " + "\n".join(heavy)
        time.sleep(0.2)
    return holder(s)


def back_to_back(s: Scratch) -> None:
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": str(WAIT_S)}  # no check passes the slot on its own
    over = {"OCTO_FEATHER_SLOT_GRACE": "0"}  # a check this makes: every grace over
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    first = run_gate(s, suite(s, "first", 31), want=0, env=AGENT)
    assert "heavy slot: held: the heavy slot for lane gh7" in first, first
    assert "holder: gh7 (granted " in unheld(s)  # its hold gone, its end recorded
    files = {f: str(s.root / f) for f in ("ready", "done")}
    second = suite(s, "second", 31)
    (second / "tests" / "gate").mkdir(parents=True)
    (second / "tests" / "gate" / "test_gate.py").write_text(STATIC.format(wait=WAIT_S, **files))
    env = {**s.env, **AGENT}
    with subprocess.Popen(gate(2), cwd=second, env=env, stdout=subprocess.PIPE, text=True) as p:
        try:
            stop = time.time() + WAIT_S
            while not Path(files["ready"]).exists():
                assert p.poll() is None, f"the second gate ended: {p.communicate()[0]}"
                assert time.time() < stop, "the static check never started"
                time.sleep(0.1)
            st = s.run([SLOT, "status"], env=over).out  # the first gate's grace over
            assert "holder: gh7 (granted " in st, st
            assert "  queue: 1. gh8 (queued " in st, st
            assert f"run holding it now: pid {p.pid} of lane gh7 since " in st, st
            assert said(s) == [], said(s)
        finally:
            Path(files["done"]).touch()
        out = p.communicate(timeout=WAIT_S)[0]
    assert p.returncode == 0, out
    assert "heavy slot: held: the heavy slot for lane gh7" in out, out
    assert "32 passed" in out, out
    st = unheld(s)  # its end recorded: inside its grace
    assert "holder: gh7 (granted " in st, st
    assert "  queue: 1. gh8 (queued " in st, st
    assert said(s) == [], said(s)
    s.run([SLOT, "settle", "--kind", "heavy"], env=over)
    st = holder(s)
    assert "holder: gh8 (granted " in st, st
    assert "  queue: none" in st, st
    why = "lane gh7's run ended, no run within the 0 s grace"
    want = [sent("w8:p1", granted_to("gh8", "heavy", until(st), why))]  # the director: none
    assert said_n(s, 1, still=1.0) == want, said(s)


# One green static check, as the gate's node id (tests/gate/heavy_slot.py's STATIC).
GREEN = """import pytest

@pytest.mark.parametrize("name", ["probe"])
def test_recipe(name):
    pass
"""


def just_test(s: Scratch, name: str, extra: str = "") -> list[str]:
    """`just test` over S's suite NAME: one green static check (the gate's node id), 31 items and
    EXTRA as one more test file; the scratch set for it (uv, pnpm) and Herdr's stand-in in place.
    The justfile puts the kit's own herdr-say first on its recipes' PATH: Herdr's stand-in is
    `herdr` here, recording each call's arguments, as SAY does."""
    s.env |= tool_homes() | {"npm_config_store_dir": pnpm_store()}
    if (s.bin / "herdr").is_symlink():  # the testkit's fake, a link: replaced, not written through
        (s.bin / "herdr").unlink()
        (s.bin / "herdr").write_text(SAY.replace("herdr-say", "herdr"))
        (s.bin / "herdr").chmod(0o755)
    big = suite(s, name, 31, extra)
    (big / "tests" / "gate").mkdir(parents=True)
    (big / "tests" / "gate" / "test_gate.py").write_text(GREEN)
    return ["just", "--justfile", str(ROOT / "justfile"), "test", str(big)]


def self_asked(s: Scratch) -> None:
    world(s)  # grace 0: a self-grant ends at the first check after its run (#1327)
    gate_ = just_test(s, "big")
    ran = s.run(gate_, env={**AGENT, "GATE_WORKERS": "2"})
    out = ran.out + ran.err
    assert "heavy slot: held: the heavy slot for lane gh7, run pid " in out, out
    assert "(granted at once: the heavy slot free, queue empty)" in out, out
    assert "32 passed" in out, out
    unheld(s)  # the gate's hold gone (it outlives pytest by its release), its grant with it
    # gh7's run holding the slot: a shell beside gh8's run, never its ancestor (else nested)
    hold = ["sh", "-c", '"$@"; :', "sh", SLOT, "hold", "--kind", "heavy", "--items", "31"]
    pipe = subprocess.PIPE
    told = (
        "octo-feather-slot: lane gh8 queued for the heavy slot, position 1, by its run in w8:p3; "
        "the slot passes to it as the queue rule says (octo-feather-slot --help) and you are told "
        "then."
    )
    wait = ["--wait", "--until", "working", "--until", "idle", "--timeout", "60000"]
    with subprocess.Popen(hold, env={**s.env, **AGENT}, stdin=pipe, stdout=pipe, text=True) as p:
        assert p.stdout is not None
        line = p.stdout.readline()
        assert line.startswith("held: the heavy slot for lane gh7"), line
        try:
            st = holder(s)
            assert "holder: gh7 (granted " in st, st
            assert " by self w9:p3, " in st, st
            no = s.run(gate_, want=REFUSED, env={**AGENT8, "GATE_WORKERS": "2"})
            # while gh7 holds the slot, so nothing passes yet: gh8 queued once, by its own run
            queue = holder(s).splitlines()[-1]  # its one entry: `; 2. ...` follows a second
            assert queue.startswith("  queue: 1. gh8 (queued "), queue
            assert queue.endswith(" by self w8:p3)"), queue
            assert ";" not in queue, queue
            want = [["agent", "prompt", "w8:p1", told, *wait]]  # none to the director, w1:p1
            assert said(s) == want, said(s)
        finally:
            p.communicate()
    out = no.out + no.err
    for want_ in (
        "lane gh8 holds no heavy grant; current holder: gh7 (granted ",
        "lane gh8 queued for the heavy slot, position 1, by self w8:p3",
        "(the static checks ran first, green; no other item ran)",
    ):
        assert want_ in out, out
    assert " passed" not in out, out


RED = "def test_red():\n    assert False\n"


def self_grant_ends(s: Scratch) -> None:
    world(s)  # grace 0: the grace is over at the first check after a run (no wall clock)
    red, green = just_test(s, "red", RED), just_test(s, "green")
    at_once = "(granted at once: the heavy slot free, queue empty)"
    ran = s.run(red, want=1, env={**AGENT, "GATE_WORKERS": "0"})
    out = ran.out + ran.err
    assert "heavy slot: held: the heavy slot for lane gh7, run pid " in out, out
    assert at_once in out, out
    assert "1 failed" in out, out  # red: the gate stops at its first failure
    unheld(s)  # gh7's hold gone, its end recorded; no run of gh7 since
    ran = s.run(green, env={**AGENT8, "GATE_WORKERS": "0"})
    out = ran.out + ran.err
    assert "heavy slot: held: the heavy slot for lane gh8, run pid " in out, out
    assert at_once in out, out
    assert "32 passed" in out, out
    assert said(s) == [], said(s)  # nobody told, the director's pane included


def grant_ends(s: Scratch) -> None:
    """A director's grant ends a bound after its lane's last run (#1412): a follow-up run of gh7
    past the grace, inside the bound, runs under it still; a status past the bound (its grace
    longer, the queue empty) shows no holder
    and the slot log's line why, nobody told; gh8's run is then granted the slot at once."""
    world(s)  # grace 0, the bound BOUND
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s))
    end(holding(s))  # the follow-up run, under the director's grant still
    st = holder(s)
    assert "holder: gh7 (granted " in st, st
    assert " by w1:p1, " in st, st
    time.sleep(1.2)  # past a bound of 1 s, set below on the status's check, its grace longer
    out = s.run(
        [SLOT, "status"], env={"OCTO_FEATHER_SLOT_BOUND": "1", "OCTO_FEATHER_SLOT_GRACE": "3"}
    ).out
    heavy = out.split("\neval (", 1)[0].splitlines()
    assert "  holder: none" in heavy, out
    why = " heavy: lane gh7's grant by w1:p1 ended (its run ended, no run within the 1 s bound)"
    assert heavy[-1].startswith("  last: "), out
    assert heavy[-1].endswith(why), out
    p = holding(s, "gh8")
    try:
        assert " by self w8:p3, " in holder(s), holder(s)  # granted at once: the slot was free
    finally:
        end(p)
    assert said(s) == [], said(s)  # nobody told, the director's pane included


def self_handed(s: Scratch) -> None:
    world(s)  # grace 0: the grace is over at the first check after a run (no wall clock)
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s, env={"OCTO_FEATHER_SLOT_GRACE": str(WAIT_S)}))  # its release's check far off
    cmd = [SLOT, "hold", "--kind", "heavy", "--items", "31"]
    env = {**s.env, **AGENT8}
    pipe = subprocess.PIPE
    with subprocess.Popen(cmd, env=env, stdin=pipe, stdout=pipe, stderr=pipe, text=True) as p:
        assert p.stdout is not None
        line = p.stdout.readline()  # a held run's line, before its stdin closes
        rest, err = p.communicate(timeout=WAIT_S)  # its stdin closed: the run's end
    out = line + rest
    assert line.startswith("held: the heavy slot for lane gh8, run pid "), (p.returncode, out, err)
    assert p.returncode == 0, (out, err)
    assert "refused" not in out, out
    assert " settle heavy: passed from lane gh7 to lane gh8" in err, err


def two_sessions(s: Scratch) -> None:
    """Holder gh7 in the default session, gh8 queued from session sb: both notices go to sb."""
    world(s)
    s.env |= {"OCTO_FEATHER_SLOT_GRACE": str(GRACE)}
    sb = s.root / "state" / "octo-feather" / "sessions" / "sb"
    (sb / "lanes").mkdir(parents=True)
    (sb / "lanes" / "gh8.toml").write_text('supervisor = "w8:p1"\n')
    (sb / "director.toml").write_text('pane = "w2:p1"\n')
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env={**DIRECTOR, "HERDR_SESSION": "sb"})
    end(holding(s))
    st = passed(s)
    said_n(s, 1, still=1.0)
    assert [r[1] for r in records(s)] == ["sb"], records(s)
    assert said(s) == [["--timeout", "60", "w8:p1", TOLD.format(until=until(st))]], said(s)


def pathless(s: Scratch) -> None:
    """#1653: the slot passed by a release from a process whose PATH holds no herdr-say (a target's
    gate run, the kit's scripts not on it) still tells the head: the kit sends through its own
    herdr-say, Herdr's stand-in `herdr` recording each call, as SAY does."""
    world(s)  # grace 0: the release's own check hands over
    (s.bin / "herdr").unlink()
    (s.bin / "herdr").write_text(SAY.replace("herdr-say", "herdr"))
    (s.bin / "herdr").chmod(0o755)
    s.without("herdr-say")
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)
    s.run([SLOT, "queue", "gh8", "--kind", "heavy"], env=DIRECTOR)
    end(holding(s))
    log = s.root / "state" / "octo-feather" / "slots" / "heavy.settle.log"  # the release's check
    stop = time.time() + WAIT_S
    while "told w8:p1" not in (out := log.read_text()):  # told or not told
        assert time.time() < stop, f"the release's check never passed the slot: {out}"
        time.sleep(0.2)
    assert " settle heavy: passed from lane gh7 to lane gh8" in out, out
    assert "told w8:p1" in out.splitlines(), out
    st = holder(s)
    why = "lane gh7's run ended, no run within the 0 s grace"
    told = granted_to("gh8", "heavy", until(st), why)
    wait = ["--wait", "--until", "working", "--until", "idle", "--timeout", "60000"]
    assert said(s) == [["agent", "prompt", "w8:p1", told, *wait]], said(s)


def waits_on(lock: Path) -> bool:
    """Whether a process waits for LOCK's flock now: a blocked request, `->`, in /proc/locks
    (proc(5): id, `->`, FLOCK, mode, access, pid, MAJOR:MINOR:INODE in hex, hex, decimal)."""
    st = lock.stat()
    at = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
    rows = (ln.split() for ln in Path("/proc/locks").read_text().splitlines())
    return any(r[1:2] == ["->"] and r[2] == "FLOCK" and r[6] == at for r in rows)


def until_waits(p: subprocess.Popen[str], lock: Path) -> None:
    """Until P waits for LOCK's flock, or has ended (the next assertion says which)."""
    while p.poll() is None and not waits_on(lock):
        time.sleep(0.01)


def stepped(
    slots: Path, p: subprocess.Popen[str], run: Mapping[str, object], *, settles: bool = True
) -> IO[str]:
    """P, a reader of SLOTS' heavy slot runs, stepped by the files locks: a take of heavy under way
    (heavy's files lock held), with SETTLES (an octo-feather-slot command, which settles each kind
    first) once P is held at eval's files lock, its heavy settle done; with P waiting for it, the
    take's flock of the slot (LOCK_NB: never refused) and its run RUN recorded; heavy's files lock
    let go. The slot's lock, held."""
    heavy, ev = slots / "heavy.files.lock", slots / "eval.files.lock"
    files = heavy.open("a")
    with ev.open("a") as e:
        if settles:
            fcntl.flock(e, fcntl.LOCK_EX)
            until_waits(p, ev)
        fcntl.flock(files, fcntl.LOCK_EX)  # a take under way
    with files:
        until_waits(p, heavy)
        read = "read the heavy slot while a take held its files lock"
        assert p.poll() is None, f"{read}: {p.args}: {p.communicate()[0]}"
        take = (slots / "heavy-0.lock").open("a")
        fcntl.flock(take, fcntl.LOCK_EX | fcntl.LOCK_NB)  # the take's flock: never refused
        (slots / "heavy-0.run.json").write_text(json.dumps(run) + "\n")
    return take


def readers_wait(s: Scratch) -> None:
    """Each reader of a slot's lock outside a take (#1401: status, hold's nested check, post-merge's
    wait on live runs) reads it only under its kind's files lock: while a take holds that lock
    the reader waits, so the take's flock (LOCK_NB) of the slot is never refused, and once the
    take's run holds the slot the reader sees it. Stepped by locks (stepped), no clock: status
    names the run; a hold under it (the run's pid its ancestor) is nested, not refused; post-merge
    --wait 0 on gh1249's real case (testkit.realcase, its recorded tape), lane gh10 archived and
    its worktree on gh10, stops step 8, the run working in that worktree."""
    world(s)
    s.run([SLOT, "grant", "gh7", "--kind", "heavy"], env=DIRECTOR)  # both files locks made
    slots = s.root / "state" / "octo-feather" / "slots"
    run = {"pid": os.getpid(), "lane": "gh7", "since": "2026-12-01T10:00:00Z", "items": 31}
    shown = "pid {pid} of lane gh7 since 2026-12-01T10:00:00Z, 31 items".format(**run)
    p = subprocess.Popen([SLOT, "status"], env=s.env, stdout=subprocess.PIPE, text=True)
    with stepped(slots, p, run):
        out, _ = p.communicate()
    assert f"  run holding it now: {shown}\n" in out, out
    (slots / "heavy-0.run.json").unlink()
    hold = [SLOT, "hold", "--kind", "heavy", "--items", "31"]
    env = {**s.env, **AGENT}
    p = subprocess.Popen(hold, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True)
    with stepped(slots, p, run):
        out, _ = p.communicate()
    nested = f"nested: under the heavy run {shown}, which holds the slot\n"
    assert (p.returncode, out) == (0, nested), out
    (s.root / "pm").mkdir()
    pm = Scratch(s.root / "pm")
    w = RealCase(pm, GH1249.tape)  # gh answers only from its recorded tape
    archive = w.lanes / "archive"
    archive.mkdir()
    (w.lanes / "gh10.toml").rename(archive / "gh10.toml")  # its archive starts step 8
    wt = pm.root / "wt"
    pm.git(w.checkout, "worktree", "add", "-q", "-b", "gh10", str(wt))
    slots = w.top / "slots"
    slots.mkdir()
    head = json.loads(recorded(GH1249.tape, f"pr view 14 --json state,headRefOid -R {REALCASE}"))
    with subprocess.Popen(["/bin/cat"], cwd=wt, stdin=subprocess.PIPE, text=True) as live:
        run = {"pid": live.pid, "lane": "gh12", "since": "2026-12-01T10:00:00Z", "items": 31}
        cmd = [kit("octo-feather-lane"), "post-merge", "14", head["headRefOid"][:12]]
        cmd += ["--lane", "gh10", "--repo", REALCASE, "--wait", "0"]
        p = subprocess.Popen(cmd, cwd=w.checkout, env=pm.env, stdout=subprocess.PIPE, text=True)
        with stepped(slots, p, run, settles=False):
            out, _ = p.communicate()
        assert live.stdin is not None
        live.stdin.close()
    named = f"heavy run pid {live.pid} of lane gh12 since 2026-12-01T10:00:00Z reads {wt}"
    stop = f"step 8 teardown: stopped: teardown waits: {named}; nothing closed or removed"
    assert p.returncode == 1, out
    assert f"\n{stop}: rerun once it ends\n" in out, out
    assert wt.is_dir(), "worktree removed under a live run"


if __name__ == "__main__":
    main(
        *map(
            settles,
            (
                readers_wait,
                refused,
                granted,
                sandboxed,
                user_mise_gate,
                queued,
                queue_free,
                old_reads_new,
                new_reads_old,
                passed_over,
                unused_alone,
                unused_running,
                revoked,
                queued_late,
                two_sessions,
                back_to_back,
                self_asked,
                self_grant_ends,
                grant_ends,
                self_handed,
                pathless,
            ),
        )
    )
