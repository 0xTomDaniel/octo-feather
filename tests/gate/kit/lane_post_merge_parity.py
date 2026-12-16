"""The scenarios of tests/gate/kit/test_lane_post_merge_parity.py (its items), this file their
command (testkit.main): scripts/octo-feather-lane post-merge step 5, the parity pass (issue 1363;
quality #acceptance-parity-pass-due, #acceptance-parity-pass-capped, #acceptance-parity-pass-told,
#acceptance-parity-network-free), offline.

The world: a target repo's origin (main: B, then three merge commits M1, M2, M3) and its clone, the
director's checkout, on main at B. PR 7, 8 and 9 (lanes gh7, gh8, gh9) were merged as M1, M2 and M3:
each routine is resumed at step 5, its lane's post-merge record holding steps 1-4 ok for its merge
and the checkout at that merge, as a merge's run leaves them (the routine's own resume,
octo-feather-lane --help, post-merge; steps 1-4 are proven by their own scenarios,
tests/gate/kit/lane_post_merge.py), so no gh is asked. The Herdr stand-in holds the director's pane
w9:p99 under the kit's own herdr-say; the systemd stand-in answers as systemd-run and systemctl; a
scratch state dir, its slots dir holding the box's fast-run turns. The target has no fast-map recipe
(the map is skipped: its own scenarios prove it). At B it holds five parity cases, a to e (b's patch
changes scripts/x, c needs tests/fixtures/c, e's new test is end-to-end, its family not proved: its
lever waits while a run holds the heavy slot), its gate-budget.toml's pass period (7 days), a wall
cap of 60 s (10 s from M2 on) and a CPU cap of 1 s, and a stand-in lever (tests/parity/lever.py,
committed): it logs each call (case, switches, HEAD, nice value, checkout, the agent identity it was
given, and with heavy the run it sees holding the heavy slot, read under the slot's files lock as
the lever reads it, "" for none) to LEVER_LOG, then does what LEVER_PLAN's entry for the case says
(heavy: as the lever on an e2e case of no proved family, it says it waits while a run holds the
heavy slot, and waits; burn: CPU seconds; sleep: seconds; exit: 0 parity holds, 1 parity fails, 2
refused, 3 not run: the old side's qc sandbox did not start, #1402), printing a line as the lever
does. Gate: a full gate's run holding the heavy slot. M1
changes scripts/x, M2 tests/fixtures/c/f and the wall cap, M3 the README. The real lever's run is
proven at its own seam (tests/gate/kit/parity_lever.py); network_free runs it through the pass, in a
target holding it.

due: the last pass began 8 days before, cases b and c proved 3 days and 1 day before, every fast-run
turn held: PR 7's routine (run from a supervisor's pane) starts the pass and goes on (exit 3), the
pass says it waits for a turn and runs no case; once a turn is free it runs a, d, e, b, c (never
proved first), each with --background, at nice 19, at M1 in a scratch worktree (removed after), with
no agent identity, so none of its runs asks a slot; e, no run holding the heavy slot, runs too;
all hold: nothing told. PR 8's routine, inside the period, starts none.
heavy: as due, but a gate run holds the heavy slot: e's lever says it waits, the pass holds e back
and runs b and c, then waits for the slot, printing the wait and the run holding it; a take under
way (the slot's files lock held) as the gate run ends finds the slot free (its flock never
refused) and the pass does not look meanwhile; once free the pass runs e again, which holds. 8 days
on (PR 8, wall cap 10 s) the gate holds the slot the whole pass: e held back to the wall cap, owed
(one pass in a row); 8 days on again (PR 9) e runs first. Each pass's stopwatch is the test's (its
unit's monotonic clock stands still until the test moves it: testkit.Monotonic), so no cap is
reached by the box's speed: PR 8's pass reaches its wall cap when, a to d run and e held back, it
waits for the slot and the test moves the clock to the cap.
capped: no pass ever; a and b burn 0.6 s of CPU each, d sleeps past the wall cap. PR 7's pass stops
at the CPU cap after a and b, c, d and e owed; a pass 8 days later (PR 8) runs c and d first, d
stopped at the wall cap, so d, e, a and b stay owed.
told: the last pass, 8 days before, proved a to d at B; at M3 (PR 9) b fails, c is refused and d
is not run (its qc sandbox did not start, the seen failure of #1402): the director gets one message
naming b and c with its lever line and its suspect merges (M1 for b's patch target, M2 for c's
needs), neither naming M3, then d and e as owed and, e owed by the two passes before and held back
by a gate run holding the heavy slot the whole pass, owed more than 2 passes in a row; a is not
named, nor d as dead: its record stays its pass at B. Its wall cap is reached as heavy's PR 8
pass reaches it: once a to d ran and the pass waits for the slot, the test moves the clock to the
cap (testkit.Monotonic), so a to d all run however busy the box is.
unit_limit: the unit's own end under a lever still running, the fallback unit's (no systemd
manager): the record holds the pass running at M1 (as step 5 writes it), a sleeping 120 s; the
unit's command, `scripts/post_merge.py --pass-job LANES --unit-run 2`, run with a 2 s limit on the
testkit's monotonic clock, moved past it once a runs (a slow box never ends the unit first). It is
driven directly, not through `octo-feather-lane post-merge`: the routine gives the unit the wall cap
plus 300 s, so through it a limit is at least five minutes away; the command is the very one step 5
starts. After it returns no lever process is left, the pass is recorded failed, a stays owed, the
worktree is gone.
network_free: the target holds the real lever and a case whose old and new test connect to a
listener on the caller's loopback: the pass's lever run, in the pass's unit, fails, and the listener
holds no connection.
"""

from __future__ import annotations

import datetime as dt
import fcntl
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, ClassVar

from herdr_messaging import ASSETS, agent, herdr_world, lines
from lane_post_merge_map import DIRECTOR, GREEN, H, Turns
from parity_lever import CONFTEST, JUSTFILE
from testkit import CLOCK, HERE, ROOT, Monotonic, Ran, Scratch, main, small_kit, unit_ended

BUDGET = (
    "parity_pass_period_days = 7\n"
    "parity_pass_wall_seconds = {wall}\n"
    "parity_pass_cpu_seconds = 1.0\n"
)
LEVER = """#!/usr/bin/env python3
import json, os, subprocess, sys, tempfile, time
from pathlib import Path

case, root = sys.argv[-1], Path(__file__).resolve().parents[2]
plan = json.loads(Path(os.environ["LEVER_PLAN"]).read_text()).get(case, {})
git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
call = {"case": case, "flags": sys.argv[1:-1], "head": git.stdout.strip(), "top": str(root)}
call["nice"] = os.getpriority(os.PRIO_PROCESS, 0)
agent = ("HERDR_PANE_ID", "OCTO_FEATHER_ROLE", "OCTO_FEATHER_PARENT")
call["agent"] = sorted(k for k in agent if k in os.environ)
call["pid"] = os.getpid()
slots = Path(os.environ["XDG_STATE_HOME"]) / "octo-feather" / "slots"


def holder():
    # as the real lever reads the heavy slot: under its files lock; the run holding it, else ""
    import fcntl
    with open(slots / "heavy.files.lock", "a") as files:
        fcntl.flock(files, fcntl.LOCK_EX)
        with open(slots / "heavy-0.lock", "a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return (slots / "heavy-0.run.json").read_text().strip()
            return ""


call["heavy"] = holder() if plan.get("heavy") else None
with open(os.environ["LEVER_LOG"], "a") as f:
    f.write(json.dumps(call) + "\\n")
t = time.process_time()
while time.process_time() - t < plan.get("burn", 0):
    pass
time.sleep(plan.get("sleep", 0))
print("restored from b: tests/old.sh", flush=True)
if call["heavy"]:
    print("lever: heavy slot: waiting from now: held by " + call["heavy"], flush=True)
    while holder():
        time.sleep(0.2)
    print("lever: heavy slot: wait ended", flush=True)
# its log dir in the world, as the real lever's sits in its kept root: a unit has no TMPDIR (#1709)
logs = tempfile.mkdtemp(prefix="parity-" + case + "-", dir=Path(os.environ["LEVER_LOG"]).parent)
rc = plan.get("exit", 0)
if rc == 2:
    sys.stderr.write("lever: refused: (a) on the clean tree the old test did not run scripts/x")
    sys.stderr.write(" (exit 1)\\n")
    sys.exit(2)
if rc == 3:
    print("defect: none  old: NOT RUN (the qc sandbox did not start; exit 1)  new: pass (exit 0)")
    print("parity not run: 1 side did not run, the qc sandbox not starting, so nothing is ", end="")
    print("proved either way (--help, Not run); logs: " + logs)
    sys.exit(3)
old = ("pass" if rc == 0 else "FAIL") + " (exit " + str(rc) + ")"
print("defect: none  old: " + old + "  new: pass (exit 0)")
print("parity " + ("holds" if rc == 0 else "FAILS") + ": want both pass with no defect, ", end="")
print("both fail on each; logs: " + logs)
sys.exit(rc)
"""
PYPROBE = """import os, socket


def test_probe() -> None:
    socket.create_connection(("127.0.0.1", int(os.environ["PROBE_PORT"])), timeout=5).close()
    print("probe: reached")
"""
CASE = 'old = "tests/old_{c}.sh"\nold_at = "0000000"\nneeds = [{needs}]\nnew = "tests/new_{c}.sh"\n'
PATCH = "x breaks\ndiff --git a/scripts/x b/scripts/x\n--- a/scripts/x\n+++ b/scripts/x\n"
STARTED = (
    r"step 5 coverage map: skipped: coverage map: skipped: .*; parity pass: started: unit "
    r"(octo-feather-parity-pass-\S+) \(systemd-run --user, wall cap {wall}s, CPU cap 1s, "
    r"limit {limit}s, its lines in {d}/pass\.log\) runs the {n} cases at {m}, oldest proof first, "
    r"{owed} owed \(not run since the last pass began\) first; the routine goes on without it"
)


def _commit(p: Scratch, seed: Path, files: dict[str, str], n: int) -> None:
    for f, text in files.items():
        (seed / f).parent.mkdir(parents=True, exist_ok=True)
        (seed / f).write_text(text)
    for f in files:
        if f.endswith((".py", ".sh")) or f == "scripts/octo-feather-slot":
            (seed / f).chmod(0o755)
    p.git(seed, "add", "-A")
    p.git(seed, "commit", "-qm", f"c{n}")


def _origin(p: Scratch, commits: list[dict[str, str]]) -> None:
    """origin.git holding COMMITS on main, and the target, a clone of it."""
    o, seed = p.root / "origin.git", p.root / "seed"
    p.run(["git", "init", "-q", "--bare", "-b", "main", str(o)])
    p.git(p.root, "init", "-q", "-b", "main", str(seed))
    for n, files in enumerate(commits):
        _commit(p, seed, files, n)
    p.git(seed, "push", "-q", str(o), "HEAD:main")
    p.run(["git", "clone", "-q", str(o), str(p.root / "target")])


def build(p: Scratch) -> None:
    base = {"gate-budget.toml": BUDGET.format(wall=60), "tests/parity/lever.py": LEVER}
    base["scripts/x"] = "x\n"
    base |= {"tests/fixtures/c/f": "f\n", "README.md": "r\n"}
    for c in "abcd":
        needs = '"tests/fixtures/c"' if c == "c" else ""
        base[f"tests/parity/{c}/case.toml"] = CASE.format(c=c, needs=needs)
    base["tests/parity/b/x-breaks.patch"] = PATCH
    # e: its new test end-to-end (its header), its case.toml naming no e2e_family
    base["tests/e.sh"] = "#!/bin/sh\n# gate: e2e\nexit 0\n"
    base["tests/parity/e/case.toml"] = CASE.format(c="e", needs="").replace(
        'new = "tests/new_e.sh"', 'new = "tests/gate/test_gate.py::test_script[tests/e.sh]"'
    )
    m2 = {"tests/fixtures/c/f": "f2\n", "gate-budget.toml": BUDGET.format(wall=10)}
    _origin(p, [base, {"scripts/x": "x1\n"}, m2, {"README.md": "r3\n"}])


def build_real(p: Scratch) -> None:
    """The target holding the real lever (copied: it finds its repo beside itself) and a gate of a
    few files, as tests/gate/kit/parity_lever.py's scratch kit holds them (its justfile's `test`
    runs the one test it names under the gate's heavy_slot.py; its conftest.py lists the gate's
    items), and one case, net, whose old item and new file connect to PROBE_PORT."""
    base = {"tests/parity/lever.py": (ROOT / "tests" / "parity" / "lever.py").read_text()}
    base["gate-budget.toml"] = BUDGET.format(wall=600) + "fast_workers = 3\nfast_runs = 1\n"
    base |= {"justfile": JUSTFILE, "tests/conftest.py": CONFTEST, "tests/test_probe.py": PYPROBE}
    for f in ("tests/gate/heavy_slot.py", "scripts/octo-feather-slot", "scripts/slot_queue.py"):
        base[f] = (ROOT / f).read_text()
    base["README.md"] = "r\n"
    # old_at HEAD: the old item is in the new file, here at every commit
    case = 'old = "tests/test_probe.py::test_probe"\nold_at = "HEAD"\nneeds = []\n'
    base["tests/parity/net/case.toml"] = case + 'new = "tests/test_probe.py"\n'
    _origin(p, [base, {"README.md": "r1\n"}, {"README.md": "r2\n"}, {"README.md": "r3\n"}])


class World:
    """The prepared world in S, the target on main at B; PLAN the stand-in lever's plan;
    `post_merge` runs the routine for PR N."""

    def __init__(
        self, s: Scratch, plan: dict[str, dict[str, float]], *, real: bool = False
    ) -> None:
        s.prepare(
            "lane-post-merge-parity-real" if real else "lane-post-merge-parity",
            build_real if real else build,
        )
        self.s, self.t = s, s.root / "target"
        revs = s.git(self.t, "rev-list", "--reverse", "origin/main").split("\n")
        self.b, self.m = revs[-4], revs[-3:]
        s.git(self.t, "checkout", "-q", "-B", "main", self.b)
        self.d = self.t / ".git" / "octo-feather" / "parity-pass"
        self.unit = ""
        self.mark = 0  # the pass's lines before the last routine's: its pass's start
        self.herdr = herdr_world(s, {DIRECTOR: agent(DIRECTOR, "director", "idle")})
        self.state = s.root / "state"
        # its runs reckoned by a kit of its own, its lever's too (on PATH): testkit small_kit; #1671
        small = small_kit(s) / "scripts"
        self.lane_cmd = str(small / "octo-feather-lane")
        (self.state / "octo-feather" / "slots").mkdir(parents=True)
        (self.state / "octo-feather" / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        (s.bin / "systemd-run").symlink_to(HERE / "systemd.py")
        self.syslog, self.log = s.root / "systemd.log", s.root / "lever.log"
        # e: an e2e case of no proved family: its lever waits while a run holds the heavy slot
        (s.root / "plan.json").write_text(json.dumps({"e": {"heavy": True}} | plan))
        for k in ("VIRTUAL_ENV", "GH_REPO"):
            s.env.pop(k, None)
        s.env |= {
            "XDG_STATE_HOME": str(self.state),
            "FAKE_SYSTEMD_LOG": str(self.syslog),
            "LEVER_LOG": str(self.log),
            "LEVER_PLAN": str(s.root / "plan.json"),
            "PATH": f"{small}{os.pathsep}{ASSETS}{os.pathsep}{s.env['PATH']}",
        }

    def seed(self, began_days: float, cases: dict[str, float]) -> None:
        """The pass record: the last pass began BEGAN_DAYS before; each case of CASES proved at B
        that many days before."""
        self.d.mkdir(parents=True, exist_ok=True)
        began = ago(began_days)
        seen = {
            c: {"result": "pass", "exit": 0, "merge": self.b, "at": ago(n), "pass": began}
            for c, n in cases.items()
        }
        rec = {"began": began, "running": None, "last": None, "cases": seen}
        (self.d / "pass.json").write_text(json.dumps(rec))

    def age(self, days: float) -> None:
        """The last pass moved DAYS back, as if it began then: its start, and each case it ran."""
        rec = self.record()
        was, rec["began"] = rec["began"], ago(days)
        for e in rec["cases"].values():
            if e.get("pass") == was:
                e["pass"] = rec["began"]
        (self.d / "pass.json").write_text(json.dumps(rec))

    def post_merge(self, n: int, **env: str) -> Ran:
        """PR N's routine (lane ghN), resumed at step 5: its record holds steps 1-4 ok for PR N's
        merge, as a merge's run leaves them (the routine's own resume: octo-feather-lane --help,
        post-merge), and the checkout is at that merge, as step 4 leaves it."""
        m = self.m[n - 7]
        self.s.git(self.t, "merge", "-q", "--ff-only", m)
        done = ("merged", "main CI", "kit refresh", "checkout")
        steps = [
            {"number": i, "name": x, "outcome": "ok", "line": f"{x} for {m[:12]}", "at": ago(0)}
            for i, x in enumerate(done, 1)
        ]
        rec = {"lane": f"gh{n}", "pr": n, "head": H, "merge": m, "base": "main", "steps": steps}
        records = self.state / "octo-feather" / "post-merge"
        records.mkdir(parents=True, exist_ok=True)
        (records / f"gh{n}.json").write_text(json.dumps(rec | {"close": None, "unit": None}))
        log = self.d / "pass.log"
        self.mark = len(log.read_text()) if log.exists() else 0
        r = self.s.run(
            [self.lane_cmd, "post-merge", str(n), H, "--lane", f"gh{n}"],
            want=3,
            cwd=self.t,
            env=env,
        )
        sys.stdout.write(f"$ octo-feather-lane post-merge {n} ...  # exit {r.rc}\n{r.out}\n")
        assert r.out.split("\n")[-1] == GREEN.format(lane=f"gh{n}", pr=n, map="skipped"), r.out
        return r

    def step5(self, r: Ran) -> str:
        return next(x for x in r.out.split("\n") if x.startswith("step 5 "))

    def started(self, r: Ran, m: str, owed: int, wall: int = 60, n: int = 5) -> None:
        """R's step 5 line says the pass started at M, its wall cap WALL, OWED cases owed first;
        its unit is self.unit from then on."""
        line = self.step5(r)
        d = re.escape(str(self.d))
        want = STARTED.format(d=d, m=m[:12], owed=owed, wall=wall, limit=wall + 300, n=n)
        got = re.fullmatch(want, line)
        assert got, f"want the pass started at {m[:12]}, {owed} owed: {line}"
        self.unit = self.unit or got[1]
        assert got[1] == self.unit, line

    def ended(self, units: int) -> None:
        """Waits until the last pass unit has ended (logged after its stop hook ran: unit_ended,
        bound only by the unit's own limits), then UNITS pass units have."""
        unit_ended(self.syslog, self.unit, wait=True)
        got = sum(f"unit {self.unit} ended" in x for x in lines(self.syslog))
        assert got == units, f"want {units} units ended, {got}: {lines(self.syslog)}"
        log = self.d / "pass.log"
        sys.stdout.write(f"# the pass's lines\n{log.read_text() if log.exists() else ''}")

    def waiting(self, said: str = "parity pass: waiting for a free fast-run turn (held: ") -> str:
        """Waits until the last routine's pass's lines say SAID, failing once its unit has ended
        without; those lines then."""
        log = self.d / "pass.log"
        while said not in (text := log.read_text()[self.mark :] if log.exists() else ""):
            if unit_ended(self.syslog, self.unit, wait=False):
                text = log.read_text()[self.mark :] if log.exists() else ""
                assert said in text, f"the pass ended, never saying {said!r}: {text}"
                break
            time.sleep(0.1)
        return text

    def calls(self) -> list[dict[str, Any]]:
        return [json.loads(x) for x in lines(self.log)]

    def said(self) -> list[str]:
        prompts = lines(self.herdr / "prompts")
        return [x.split("\t", 1)[1] for x in prompts if x.startswith(DIRECTOR)]

    def record(self) -> dict[str, Any]:
        return json.loads((self.d / "pass.json").read_text())

    def show(self) -> None:
        """The pass record, on stdout: what a demo reads."""
        sys.stdout.write(f"# the pass record, {self.d / 'pass.json'}\n")
        sys.stdout.write(json.dumps(self.record(), indent=1) + "\n")

    def trees(self) -> list[str]:
        out = self.s.git(self.t, "worktree", "list", "--porcelain")
        return [x for x in out.split("\n") if x.startswith("worktree ")]


class Gate:
    """A full gate's run holding the box's heavy slot in the state dir STATE, as
    octo-feather-slot hold's take leaves it (heavy-0.lock flocked, heavy-0.run.json its run),
    until release."""

    RUN: ClassVar[dict[str, object]] = {
        "lane": "gh5",
        "since": "2026-12-01T10:00:00Z",
        "items": 400,
    }

    def __init__(self, state: Path) -> None:
        self.slots = state / "octo-feather" / "slots"
        self.f = (self.slots / "heavy-0.lock").open("a")
        fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        (self.slots / "heavy-0.run.json").write_text(json.dumps({"pid": os.getpid()} | self.RUN))
        self.shown = f"pid {os.getpid()} of lane gh5 since 2026-12-01T10:00:00Z, 400 items"

    def release(self) -> None:
        (self.slots / "heavy-0.run.json").unlink(missing_ok=True)
        self.f.close()


def ago(days: float) -> str:
    then = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    return then.isoformat(timespec="seconds")


def due(s: Scratch) -> None:
    w = World(s, {})
    m1 = w.m[0]
    w.seed(8, {"b": 3, "c": 1})
    turns = Turns(w.state)
    try:
        r = w.post_merge(7, OCTO_FEATHER_ROLE="supervisor")
        w.started(r, m1, 3)  # a, d and e, never proved
        w.waiting()  # every fast-run turn held: the pass waits, no case run
        assert w.calls() == [], f"a case ran while every fast-run turn was held: {w.calls()}"
    finally:
        turns.release()
    w.ended(1)
    calls = w.calls()
    assert [c["case"] for c in calls] == ["a", "d", "e", "b", "c"], calls
    for c in calls:
        assert c["nice"] == 19, f"want the lowest priority: {calls}"
        assert (c["head"], c["agent"], c["flags"]) == (m1, [], ["--background"]), calls
        assert c["top"] != str(w.t), f"run in the checkout, not a scratch worktree: {calls}"
    rec = w.record()
    for c in "abcde":  # e, of no proved family, run: no run held the heavy slot
        e = rec["cases"][c]
        assert (e["result"], e["exit"], e["merge"]) == ("pass", 0, m1), rec
        assert e["line"].startswith("parity holds: "), rec
        assert Path(e["log"]).is_file(), rec
    last = rec["last"]
    assert (last["result"], last["owed"], last["held"]) == ("done", [], []), rec
    assert rec["running"] is None, rec
    assert len(w.trees()) == 1, w.trees()
    assert w.said() == [], f"told with no dead case: {w.said()}"
    r = w.post_merge(8)
    line = w.step5(r)
    assert re.search(r"; parity pass: not due: the last began \S+, 0\.0 days ago", line), line
    assert line.endswith("(period 7 days)"), line
    assert len(w.calls()) == 5, f"a merge inside the period ran cases: {w.calls()}"
    assert sum(" --unit=octo-feather-parity-pass-" in x for x in lines(w.syslog)) == 1


def capped(s: Scratch) -> None:
    w = World(s, {"a": {"burn": 0.6}, "b": {"burn": 0.6}, "d": {"sleep": 120}})
    m1, m2, _ = w.m
    w.started(w.post_merge(7), m1, 0)
    w.ended(1)
    assert [c["case"] for c in w.calls()] == ["a", "b"], w.calls()
    w.show()
    last = w.record()["last"]
    assert (last["result"], last["owed"]) == ("capped", ["c", "d", "e"]), last
    assert last["why"].startswith("the CPU cap, 1 s, reached ("), last
    w.age(8)
    w.started(w.post_merge(8), m2, 3, wall=10)
    w.ended(2)
    assert [c["case"] for c in w.calls()] == ["a", "b", "c", "d"], w.calls()
    w.show()
    rec = w.record()
    last = rec["last"]
    assert (last["result"], last["owed"]) == ("capped", ["d", "e", "a", "b"]), last
    assert last["why"] == "the wall cap, 10 s, reached while d ran: stopped", last
    assert "d" not in rec["cases"], rec
    assert (rec["cases"]["c"]["merge"], rec["cases"]["a"]["merge"]) == (m2, m1), rec
    assert len(w.trees()) == 1, w.trees()
    assert w.said() == [], w.said()


def heavy(s: Scratch) -> None:
    w = World(s, {})
    clock = Monotonic(s)  # each pass's stopwatch: no cap reached until the test moves it
    m1, m2, m3 = w.m
    _held_back(w, m1)
    # the slot held for a whole pass: e held back at the wall cap, owed, run first in the next
    w.age(8)
    gate = Gate(w.state)
    try:
        w.started(w.post_merge(8), m2, 0, wall=10)
        w.waiting("parity pass: heavy slot: waiting from ")  # a to d run, e held back
        clock.at(10)  # the wall cap reached while the pass waits for the slot
        w.ended(2)
    finally:
        gate.release()
    calls = [c["case"] for c in w.calls()[6:]]  # e, run last in the pass before, last
    assert (sorted(calls[:4]), calls[4:]) == (["a", "b", "c", "d"], ["e"]), calls
    w.show()
    last = w.record()["last"]
    assert (last["result"], last["owed"], last["held"]) == ("capped", ["e"], ["e"]), last
    assert last["why"].startswith("the wall cap, 10 s, reached ("), last
    assert last["owed_for"] == {"e": 1}, last
    # e's last proof in the same second as the others' (#1399 rework: a busy box): still first
    rec = w.record()
    rec["cases"]["e"]["at"] = max(e["at"] for e in rec["cases"].values())
    (w.d / "pass.json").write_text(json.dumps(rec))
    w.age(8)
    w.started(w.post_merge(9), m3, 1, wall=10)
    w.ended(3)
    calls = [c["case"] for c in w.calls()[11:]]  # e, owed, first
    assert (calls[:1], sorted(calls[1:])) == (["e"], ["a", "b", "c", "d"]), calls
    assert w.record()["last"]["owed"] == [], w.record()
    assert w.said() == [], w.said()


def _held_back(w: World, m1: str) -> None:
    """heavy's first pass, PR 7's at M1 (its scenario in the module docstring)."""
    w.seed(8, {"b": 3, "c": 1})
    gate = Gate(w.state)
    try:
        w.started(w.post_merge(7), m1, 3)  # a, d and e, never proved
        text = w.waiting("parity pass: heavy slot: waiting from ")
        calls = w.calls()
        assert [c["case"] for c in calls] == ["a", "d", "e", "b", "c"], calls
        assert calls[2]["heavy"] == json.dumps({"pid": os.getpid()} | Gate.RUN), calls
        held = "parity pass: e: held back: lever: heavy slot: waiting from now: held by "
        assert held in text, text
        assert text.index(held) < text.index("parity pass: b: pass (exit 0)"), text
        assert "parity pass: c: pass (exit 0)" in text, text  # not blocked behind e
        wait = [x for x in text.splitlines() if x.startswith("parity pass: heavy slot: waiting")]
        assert wait[0].endswith(f": held by {gate.shown}"), text
        assert "e" not in w.record()["cases"], w.record()
        # a take under way (its files lock held) as the gate run ends: the pass looks at no slot
        # lock meanwhile, so the take's own flock of the slot is never refused
        with (gate.slots / "heavy.files.lock").open("a") as files:
            fcntl.flock(files, fcntl.LOCK_EX)
            gate.release()
            time.sleep(2.5)  # past the pass's next look
            with (gate.slots / "heavy-0.lock").open("a") as take:
                fcntl.flock(take, fcntl.LOCK_EX | fcntl.LOCK_NB)
            log = (w.d / "pass.log").read_text()
            assert "parity pass: heavy slot: wait ended" not in log, log
    finally:
        gate.release()
    w.ended(1)
    calls = w.calls()
    assert [c["case"] for c in calls] == ["a", "d", "e", "b", "c", "e"], calls
    assert calls[-1]["heavy"] == "", calls  # started with no run holding the heavy slot
    log = (w.d / "pass.log").read_text()
    assert f"no run holds it (last held by {gate.shown})" in log, log
    rec = w.record()
    assert (rec["cases"]["e"]["result"], rec["cases"]["e"]["merge"]) == ("pass", m1), rec
    assert (rec["last"]["result"], rec["last"]["owed"], rec["last"]["held"]) == ("done", [], [])


def told(s: Scratch) -> None:
    w = World(s, {"b": {"exit": 1}, "c": {"exit": 2}, "d": {"exit": 3}})
    m1, m2, m3 = w.m
    w.seed(8, dict.fromkeys("abcd", 8))
    rec = w.record()
    rec["last"] = {"owed": ["e"], "owed_for": {"e": 2}}  # e owed by the last two passes
    (w.d / "pass.json").write_text(json.dumps(rec))
    clock = Monotonic(s)  # the pass's stopwatch: its wall cap reached only when the test moves it
    gate = Gate(w.state)  # held the whole pass: e held back to the wall cap
    try:
        w.started(w.post_merge(9), m3, 1, wall=10)  # e, never proved
        w.waiting("parity pass: heavy slot: waiting from ")  # a to d run, e held back
        clock.at(10)  # the wall cap reached while the pass waits for the slot
        w.ended(1)
    finally:
        gate.release()
    w.show()
    said = w.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == 1, said
    parts = said[0].split(" | ")
    assert re.fullmatch(
        rf"parity pass at {m3[:12]} \(lane gh9, PR #9, began \S+\): 2 dead cases, each no longer "
        "proving its new test",
        parts[0],
    ), said
    log = w.d / "logs"
    b, c = parts[1], parts[2]
    assert b.startswith(
        "b: fails (exit 1): parity FAILS: want both pass with no defect, both fail on each; logs: "
    ), b
    assert f" (log {log}/b.log); suspect merges since its last pass at {w.b[:12]}: " in b, b
    assert c.startswith(
        "c: refused (exit 2): lever: refused: (a) on the clean tree the old test did not run "
        f"scripts/x (exit 1) (log {log}/c.log); suspect merges since its last pass at {w.b[:12]}: "
    ), c
    assert re.search(rf": {m1[:7]}[0-9a-f]* c1$", b), f"want M1 alone, b's patch target: {b}"
    assert re.search(rf": {m2[:7]}[0-9a-f]* c2$", c), f"want M2 alone, c's needs: {c}"
    owed = ["owed to the next pass: e d", "owed more than 2 passes in a row: e (3 passes)"]
    assert parts[3:] == owed, said
    rec = w.record()
    assert [rec["cases"][x]["result"] for x in "abcd"] == ["pass", "fails", "refused", "pass"]
    assert rec["cases"]["d"]["merge"] == w.b, rec  # d not run: its record its pass at B
    text = (w.d / "pass.log").read_text()
    assert "parity pass: d: not run (exit 3): parity not run: 1 side did not run, " in text, text


def unit_limit(s: Scratch) -> None:
    w = World(s, {"a": {"sleep": 120}})
    m1 = w.m[0]
    w.s.git(w.t, "merge", "-q", "--ff-only", m1)  # the checkout at the merge, as step 4 leaves it
    w.seed(8, {})
    rec = w.record()
    began = ago(0)
    rec["began"] = began
    rec["running"] = {"merge": m1, "lane": "gh7", "pr": 7, "unit": "u", "how": "start_new_session"}
    rec["running"] |= {"began": began, "wall": 60, "cpu": 1, "tree": "", "dead": [], "held": []}
    (w.d / "pass.json").write_text(json.dumps(rec))
    lanes = str(w.state / "octo-feather" / "lanes")
    pm = str(ROOT / "scripts" / "post_merge.py")
    # the unit's limit on the clock's stand-in: reached only when the test moves it, once a runs
    clock = Monotonic(s)
    path = [str(CLOCK), *filter(None, s.env.get("PYTHONPATH", "").split(os.pathsep))]
    env = s.env | {"PYTHONPATH": os.pathsep.join(path)}
    cmd = [pm, "--pass-job", lanes, "--unit-run", "2"]
    with subprocess.Popen(cmd, cwd=w.t, env=env, stdout=subprocess.PIPE, text=True) as p:
        end = time.monotonic() + 60  # for safety only: a's run starts at once
        while not w.calls() and p.poll() is None and time.monotonic() < end:
            time.sleep(0.1)
        clock.at(3)
        out = p.communicate(timeout=60)[0].rstrip("\n")
    rc = p.returncode
    sys.stdout.write(f"$ post_merge.py --pass-job LANES --unit-run 2  # exit {rc}\n{out}\n")
    assert rc == 0, f"exit {rc}: {out}"
    r = Ran(rc, out, "")
    calls = w.calls()
    assert [c["case"] for c in calls] == ["a"], calls
    pid = calls[0]["pid"]
    end = time.monotonic() + 5  # the lever, its parent killed, is reaped by init
    while Path(f"/proc/{pid}").exists() and time.monotonic() < end:
        time.sleep(0.1)
    state = (
        Path(f"/proc/{pid}/stat").read_text().split()[2]
        if Path(f"/proc/{pid}").exists()
        else "gone"
    )
    assert state == "gone", f"lever pid {pid} still there ({state}) after the unit ended: {r.out}"
    rec = w.record()
    last = rec["last"]
    assert (rec["running"], last["result"]) == (None, "failed"), rec
    assert last["why"].endswith(" ended timeout (killed KILL) while the pass ran"), rec
    assert (last["owed"][:1], "a" in rec["cases"]) == (["a"], False), rec
    assert len(w.trees()) == 1, w.trees()


def network_free(s: Scratch) -> None:
    if shutil.which("bwrap") is None:
        sys.exit("bwrap is not on PATH: the lever refuses to run without it (lever.py --help)")
    w = World(s, {}, real=True)
    with socket.create_server(("127.0.0.1", 0)) as srv:
        port = str(srv.getsockname()[1])
        r = w.post_merge(7, PROBE_PORT=port)
        line = w.step5(r)
        got = re.search(r"parity pass: started: unit (octo-feather-parity-pass-\S+) ", line)
        assert got, line
        w.unit = got[1]
        w.ended(1)
        srv.settimeout(0)
        reached = 0
        while True:
            try:
                srv.accept()[0].close()
            except OSError:  # none pending
                break
            reached += 1
    e = w.record()["cases"]["net"]
    assert (e["result"], e["exit"]) == ("fails", 1), e
    assert reached == 0, f"{reached} connection(s) reached the caller's loopback: {e}"
    for side in ("old", "new"):
        out = (Path(e["logs"]) / f"none.{side}.log").read_text()
        assert "Connection refused" in out, out  # it tried, and found no listener
        assert "probe: reached" not in out, out


if __name__ == "__main__":
    main(due, heavy, capped, told, unit_limit, network_free)
