#!/usr/bin/env python3
"""E2e family proof run (#1394; rule #1369, tests/parity/lever.py --help, E2e families; the test:
director's ruling on #1394, evidence/gh1393/e2e-families.md, The test). It rebuilds gh1343's
uncommitted beside.sh, more-gates.sh, sampler and table.py (evidence/gh1343/e2e-families.md, How
it was run) as one stdlib script. Run it from the repo root of the worktree whose HEAD is under
test; it runs nothing there (step 0b).

  evidence/gh1393/beside.py run [--main REF] [--controls N] [--max-gates N] [--tries N]
                                [--probe S] [--out DIR] [--family NAME] [--mark CASE] CASE...
  evidence/gh1393/beside.py verdict [--main REF] [--controls N] CASE...

run, in order:
  0. Refused for a CASE already recorded above the window (its verdict below, from its kept
     runs): it is never rerun until it fits (ruling #1394, c).
  0b. The proof tree (director's terms, #1396): a detached worktree of HEAD, <this worktree>-proof
     beside it (a short path: a gate item quotes kit paths cut at 120 characters), created or
     taken; nobody edits it while a run goes. Refused (exit 2, its diff printed) when it is
     dirty. Each CASE and each --mark CASE still unmarked at HEAD gets `e2e_family = --family`
     in one proof commit on HEAD (identity and dates fixed: the same marks on the same HEAD are
     the same commit, so its same-tree controls count again; never on a branch). Then `uv sync
     --offline` and `mise trust` there. Every gate and lever below runs in it; a try after which
     it is dirty fails (its diff printed and kept in run.json).
  1. The heavy slot: `octo-feather-slot hold --kind heavy --items 999`, its stdin kept open for
     the whole run, so every gate below runs nested under it (octo-feather-slot --help, hold). On
     a refusal (the lane queued) it asks again every 60 s until held.
  2. Controls: `just check` alone (control-N.log), as many as the tree lacks of --controls
     (default 2) same-tree alone gates (the verdict's window, below).
  3. A snapshot of what a lever or a test could leave: parity-kit-* in the git common dir's
     octo-feather/, parity-mise-state-*, lever-old-*, lever-items-* in the temp dir, the slots
     dir's *.run.json, the user's systemd units, processes naming parity-kit- or a probe.
  4. Gates: `just check` back to back (gate-N.log), until every case is done, the gate running
     then let finish; at most --max-gates (default 12).
  5. Levers, one at a time, the first once gate 1 has started: each CASE as
       systemd-run --user --scope -p MemoryAccounting=yes -- sh -c 'lever.py --background CASE;
       memory.peak and cpu.stat of the scope read at exit'
     (CASE-tryK.lever.log). A try with no overlap seen (below) and a gate still to come is
     repeated, up to --tries (default 3) tries per case.
  6. A sampler, every 1 s (sampler.log): each process whose argv has an argument ending in a
     probe (default: each case's old test path, before any ::item, e.g. /tests/spend-ledger.sh;
     a probe `PATH ARG` matches an argument ending in PATH followed by the argument ARG: a test
     that execs a shared script with its section's name, as tests/qa-history.sh execs
     tests/gate/kit/qa_sections.py history, #1395),
     told to the gate or the lever side by its ancestors; plus MemAvailable and load. Overlap: a
     tick seeing the probe under both a gate and the lever. Each tick also records what the
     lever's own process tree is (`own`): every pid under the lever's scope, and every scratch
     path (step 3's kinds) in its processes' cwd, argv or environment.
  7. After the last gate: the snapshot again. What is new in it and is the run's own lever's is
     a leftover (attribution, #1395: the director's answer on #1395): a scratch dir the lever's
     tree used (sampler `own` paths, or named in its kept log dir or lever log), a slot record
     or process of a pid in its tree, its own scope unit. What is new and not its own is load,
     another lane's or worker's live run, recorded apart (`load`), no leftover. The lever's own
     log dirs (TMPDIR/parity-CASE-*, kept by design: lever --help) are listed apart. A kept
     run's leftovers are recomputed by this rule from its before, after, sampler.log and lever
     logs, so a run written before the attribution (no `own` ticks) is judged by the same rule
     on what it recorded.
  8. run.json in the output dir (--out, else runs/<UTC stamp>/ beside this file; one that exists
     is refused), then the verdict of its cases, as `verdict` prints it. Raw logs are never
     committed (#1396): they stay in ${XDG_STATE_HOME:-~/.local/state}/octo-feather/beside-runs/
     <stamp>/, run.json's `logs` naming that dir and each file's sha256.
  The case must carry `e2e_family` while it runs (the proof commit, 0b); unmarked, its lever
  starts it only while no run holds the heavy slot (lever --help, E2e families), and this run
  holds that slot throughout, so it never starts. SIGINT or SIGTERM
  stops the gates and the lever (SIGTERM to their process groups: the lever cleans up, its
  --help, Stopping), releases the slot and still writes run.json. Smoke: --controls 0
  --max-gates 1 --tries 1.

verdict: computed from every kept run of each CASE (runs/*/run.json) and the gate's own record,
~/.local/state/octo-feather/check-runs.jsonl, by exactly this rule (ruling #1394, a):
  window   the CASE's gate item (`new` in case.toml: an exact pytest id, or a file or a
           parametrized function: its items summed) in the 30 newest full green gates on main
           (head reachable from --main, default origin/main) started before the CASE's first
           kept run, plus the --controls (default 2) newest same-tree alone gates (repo and head
           of its newest kept run, no kept run's gate). Its range is their min to max item
           time; each gate is named.
  void     a kept run whose dir holds void.txt (its cause and evidence; only a red gate shown
           caused outside the lever and the case, by the director's word, #1396): judged by
           nothing, its tries listed as `void: <void.txt's first line>` with their times. A line
           `not void: try N` keeps try N's lever judged (a real red stays red), its gates void.
  beside   measurement fix (#1396, director's terms): a try is a beside measurement only when
           overlap was seen in it, whatever its time; a try with none stays listed, its time and
           `no overlap: excluded`, and gives no beside item time.
  pass     every lever try exits 0 (parity holds), every gate overlapping a try exits 0 and
           holds the item, every kept run left nothing behind and recorded its peak memory, the
           window is whole (30 and the controls), and no beside item time is above the range's
           max. One below its min passes, reported `faster beside`.
  no verdict yet
           no try with overlap seen: no beside measurement at all.
  red try  a lever try not exiting 0, or a gate beside it not green, in a run not void (#1402):
           the case is not proved and runs only with the heavy slot free, unless 3 clean
           overlapping tries (overlap seen, the lever and every gate beside green) pass by the
           rest of this rule.
  minimum  (stated addition, 2026-12-03, owner ruling 2026-12-02 on #1404; every family alike)
           a case passes only on at least 3 overlapping tries (overlap seen, the lever and every
           gate beside green); on fewer it is not proved, naming its count and the 3 wanted.
  not proved beside a full gate: runs only with the heavy slot free
           a beside item time above the range's max (c): `run` refuses the CASE
           from then on; unmarked, its lever starts it only while no run holds the heavy slot
           (tests/parity/lever.py --help, E2e families).
  not proved
           any other condition failing, each named.
It prints, per CASE, the effect seen (b): item time, the item's own CPU and gate wall, median and
max, alone (the window) against beside; then each beside try and each window gate. Exit 0 when
every CASE passes, else 1.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import signal
import statistics
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, cast

import tomllib

if TYPE_CHECKING:
    from collections.abc import Callable

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "octo-feather"
TMP = Path(os.environ.get("TMPDIR") or "/tmp")  # noqa: S108  the temp dir the lever's mkdtemp uses
WINDOW = 30  # full green gates on main (ruling #1394, a)
LEVER_SH = (
    'tests/parity/lever.py --background "$1"; rc=$?; '
    'cg="/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)"; '
    'cat "$cg/memory.peak" >"$2.peak"; cat "$cg/cpu.stat" >"$2.cpu"; exit $rc'
)
KEPT = "log dirs, kept by the lever (--help)"
# A case above the window (ruling #1394, c; #1396: below it passes): its route since #1399.
OUT = "not proved beside a full gate: runs only with the heavy slot free"
# A scratch path a lever makes (snapshot's scratch dirs): its root, as the snapshot names it.
SCRATCH = re.compile(
    r"/[^\s'\"=:,;]*/(?:parity-kit-|parity-mise-state-|lever-old-|lever-items-)\w+"
)
stopping = threading.Event()


def now() -> float:
    return time.time()


def iso(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def say(msg: str) -> None:
    print(f"{iso(now())} {msg}", flush=True)  # noqa: T201  the run's own log


def git(*a: str, cwd: Path | None = None) -> str:
    return subprocess.run(
        ["git", *a],  # noqa: S607  git from PATH, as every kit script runs it
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


# The edges: check-runs.jsonl (the gate writes it), case.toml (the lever's contract) and this
# script's own run.json. Hand-written shape checks, each field read checked and unknown keys
# refused: the kit has no schema library and its scripts stay stdlib-only (AGENTS.md).
class BadShapeError(ValueError):
    pass


def obj(v: object, keys: frozenset[str], what: str) -> dict[str, object]:
    if not isinstance(v, dict):
        msg = f"{what}: not an object"
        raise BadShapeError(msg)
    d = cast("dict[object, object]", v)
    if extra := sorted(str(k) for k in d if k not in keys):
        msg = f"{what}: unknown key {', '.join(extra)}"
        raise BadShapeError(msg)
    return {str(k): x for k, x in d.items()}


def text(d: dict[str, object], k: str, what: str) -> str:
    v = d.get(k)
    if not isinstance(v, str):
        msg = f"{what}: {k} not a string"
        raise BadShapeError(msg)
    return v


def num(d: dict[str, object], k: str, what: str) -> float:
    v = d.get(k)
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        msg = f"{what}: {k} not a number"
        raise BadShapeError(msg)
    return float(v)


def opt_num(d: dict[str, object], k: str, what: str) -> float | None:
    return None if d.get(k) is None else num(d, k, what)


def whole(d: dict[str, object], k: str, what: str) -> int:
    v = d.get(k)
    if isinstance(v, bool) or not isinstance(v, int):
        msg = f"{what}: {k} not a whole number"
        raise BadShapeError(msg)
    return v


def opt_whole(d: dict[str, object], k: str, what: str) -> int | None:
    return None if d.get(k) is None else whole(d, k, what)


def items(v: object, what: str) -> list[object]:
    if not isinstance(v, list):
        msg = f"{what}: not a list"
        raise BadShapeError(msg)
    return cast("list[object]", v)


def texts(v: object, what: str) -> list[str]:
    out = items(v, what)
    if not all(isinstance(x, str) for x in out):
        msg = f"{what}: not a list of strings"
        raise BadShapeError(msg)
    return [str(x) for x in out]


@dataclass(frozen=True)
class Case:
    name: str
    old: str
    new: str
    family: str | None


CASE_KEYS = frozenset({"old", "old_at", "needs", "new", "ran", "e2e_family"})


def load_case(root: Path, name: str) -> Case:
    f = root / "tests" / "parity" / name / "case.toml"
    if not f.is_file():
        sys.exit(f"beside: no case {name}: no {f}")
    d = obj(cast("object", tomllib.loads(f.read_text())), CASE_KEYS, str(f))
    fam = d.get("e2e_family")
    return Case(
        name, text(d, "old", str(f)), text(d, "new", str(f)), fam if isinstance(fam, str) else None
    )


@dataclass(frozen=True)
class Step:
    name: str | None
    node: str | None
    seconds: float
    cpu_s: float | None


STEP_KEYS = frozenset({"name", "node", "result", "seconds", "cpu_s", "cpu_shared"})
ROW_KEYS = frozenset(
    {"start", "repo", "head", "total_s", "exit", "tier", "steps", "load1_start", "load1_end"}
    | {"not_run", "jobs", "stopped", "sum_s"}
)


@dataclass(frozen=True)
class GateRow:
    """One check-runs.jsonl line: a gate run."""

    start: str
    repo: str
    head: str | None  # null: a run outside a git repo
    tier: str | None
    exit: int
    total_s: float
    steps: tuple[Step, ...]

    def item(self, new: str) -> tuple[float, float] | None:
        """NEW's time and CPU in this run (a file or a parametrized function: its items summed);
        None without it."""
        node = [s.node or "" for s in self.steps]
        hit = [
            s
            for s, n in zip(self.steps, node, strict=True)
            if n == new or n.startswith((new + "::", new + "["))
        ]
        if not hit:
            return None
        return sum(s.seconds for s in hit), sum(s.cpu_s or 0 for s in hit)

    def json(self) -> dict[str, object]:
        return {
            "start": self.start,
            "repo": self.repo,
            "head": self.head,
            "tier": self.tier,
            "exit": self.exit,
            "total_s": self.total_s,
            "steps": [
                {"name": s.name, "node": s.node, "seconds": s.seconds, "cpu_s": s.cpu_s}
                for s in self.steps
            ],
        }


def gate_row(v: object) -> GateRow:
    d = obj(v, ROW_KEYS, "check-runs row")
    steps: list[Step] = []
    for x in items(d.get("steps"), "check-runs steps"):
        s = obj(x, STEP_KEYS, "check-runs step")
        node, name = s.get("node"), s.get("name")
        steps.append(
            Step(
                name if isinstance(name, str) else None,
                node if isinstance(node, str) else None,
                num(s, "seconds", "step"),
                opt_num(s, "cpu_s", "step"),
            )
        )
    tier, head = d.get("tier"), d.get("head")
    if head is not None and not isinstance(head, str):
        msg = "row: head not a string or null"
        raise BadShapeError(msg)
    return GateRow(
        text(d, "start", "row"),
        text(d, "repo", "row"),
        head,
        tier if isinstance(tier, str) else None,
        whole(d, "exit", "row"),
        num(d, "total_s", "row"),
        tuple(steps),
    )


def check_runs() -> tuple[list[GateRow], int]:
    """The gate's record, oldest first, and how many lines it skipped as of no known shape."""
    f = STATE / "check-runs.jsonl"
    rows: list[GateRow] = []
    bad = 0
    for line in f.read_text().splitlines() if f.is_file() else []:
        try:
            rows.append(gate_row(cast("object", json.loads(line))))
        except (ValueError, BadShapeError):  # noqa: PERF203  a bad line counted, never fatal
            bad += 1
    return rows, bad


@dataclass
class Gate:
    n: int
    start: float
    exit: int | None = None
    end: float | None = None
    record: GateRow | None = None

    def json(self) -> dict[str, object]:
        rec = self.record.json() if self.record else None
        return {"n": self.n, "start": self.start, "exit": self.exit, "end": self.end, "record": rec}


@dataclass
class Try:
    case: str
    attempt: int
    start: float
    exit: int | None = None
    end: float | None = None
    peak_mib: int | None = None
    cpu_s: float | None = None
    overlap_ticks: list[str] = field(default_factory=list[str])
    dirty: str = ""  # the proof tree's status and diff at the try's end: empty when clean

    def json(self) -> dict[str, object]:
        return {
            "case": self.case,
            "try": self.attempt,
            "start": self.start,
            "exit": self.exit,
            "end": self.end,
            "peak_mib": self.peak_mib,
            "cpu_s": self.cpu_s,
            "overlap_ticks": self.overlap_ticks,
            "dirty": self.dirty,
        }


@dataclass(frozen=True)
class Kept:
    """One kept run: runs/STAMP/run.json."""

    path: Path
    start: str
    head: str
    cases: tuple[str, ...]
    gates: tuple[Gate, ...]
    tries: tuple[Try, ...]
    leftovers: dict[str, list[str]]
    void: str  # void.txt's first line: a red gate's cause outside lever and case; "" if none
    not_void: frozenset[int]  # void.txt's `not void: try N` lines: tries still judged, lever only


RUN_KEYS = frozenset(
    {"start", "head", "dirty", "cases", "probes", "gates", "levers", "before", "after"}
    | {"leftovers", "load", "alone", "verdicts"}  # written for the record, recomputed (kept)
    | {"logs"}  # the raw logs' dir in the state dir, and each file's sha256 (#1396)
)
# A case with a real red try passes only on this many clean overlapping tries (director, #1402).
CLEAN_AFTER_RED = 3
# Every case passes only on this many clean overlapping tries (addition 2026-12-03, owner, #1404).
MIN_OVERLAPPING = 3
# Raw logs are never committed (director, #1396): each run's stay here, run.json names them.
RAW = STATE / "beside-runs"


def raw_logs(d: Path) -> dict[str, object]:
    """run.json's `logs`: the raw dir D and each file's sha256 in it."""
    files = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(d.iterdir())
        if f.is_file()
    }
    return {"dir": str(d), "sha256": files}


TICK_KEYS = frozenset({"t", "sides", "pids", "mem_avail_mib", "load1", "own"})


def ints(v: object, what: str) -> list[int]:
    xs = items(v, what)
    if not all(isinstance(x, int) and not isinstance(x, bool) for x in xs):
        msg = f"{what}: not a list of integers"
        raise BadShapeError(msg)
    return cast("list[int]", xs)


def own_evidence(run_dir: Path) -> tuple[set[int], set[str]]:
    """What the run's own lever tree was: its pids and the scratch paths it used, from the run's
    sampler.log (each tick's lever-side pids, and its `own` record) and its lever logs (each try's
    log, and the kept log dir it names last), so a run written before `own` is judged too."""
    pids: set[int] = set()
    paths: set[str] = set()
    log = run_dir / "sampler.log"
    w = str(log)
    for line in log.read_text().splitlines() if log.is_file() else []:
        tick = obj(cast("object", json.loads(line)), TICK_KEYS, w)
        sides = tick.get("pids")
        if not isinstance(sides, dict):
            msg = f"{w}: pids not an object"
            raise BadShapeError(msg)
        for s, ps in cast("dict[str, object]", sides).items():
            if s.startswith("lever"):
                pids.update(ints(ps, w))
        if "own" in tick:
            own = obj(tick["own"], frozenset({"pids", "paths"}), w)
            pids.update(ints(own.get("pids"), w))
            paths.update(texts(own.get("paths"), w))
    for lv in sorted(run_dir.glob("*.lever.log")):
        t = lv.read_text(errors="replace")
        paths.update(SCRATCH.findall(t))
        for m in re.finditer(r"logs: (/\S+)", t):
            for f in sorted(Path(m.group(1)).rglob("*")):
                if f.is_file():
                    paths.update(SCRATCH.findall(f.read_text(errors="replace")))
    return pids, paths


def attribute(
    new: dict[str, list[str]], pids: set[int], paths: set[str], units: tuple[str, ...]
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """New snapshot entries split into the run's own lever's (leftovers) and the rest (load:
    another lane's or worker's live run); KEPT stays a leftovers key, the verdict lists it apart."""

    def mine(kind: str, x: str) -> bool:
        if kind == "scratch dirs":
            return x in paths
        if kind == "slot records":
            m = re.search(r"lever-(\d+)\.run\.json|pid (\d+)$", x)
            return bool(m) and int(m.group(1) or m.group(2)) in pids
        if kind == "processes":
            return int(x.split(maxsplit=1)[0]) in pids or any(p in x for p in paths)
        if kind == "units":
            return x.startswith(units)
        return True

    left = {k: [x for x in v if mine(k, x)] for k, v in new.items()}
    load = {k: [x for x in v if not mine(k, x)] for k, v in new.items()}
    return left, load


def expand_repo(row: GateRow) -> GateRow:
    """A committed run.json's gate record: its repo as ~/... (#237), expanded."""
    return replace(row, repo=os.path.expanduser(row.repo))


def expanded(xs: list[str]) -> list[str]:
    """A committed run.json's snapshot entries: each ~/... (#237) expanded."""
    return [os.path.expanduser(x) for x in xs]


def kept(path: Path) -> Kept:
    w = str(path)
    d = obj(cast("object", json.loads(path.read_text())), RUN_KEYS, w)
    logs = obj(d.get("logs", {"dir": str(path.parent)}), frozenset({"dir", "sha256"}), w)
    raw = Path(text(logs, "dir", w)).expanduser()  # committed as ~/... (#237)
    gates: list[Gate] = []
    for x in items(d.get("gates"), w):
        g = obj(x, frozenset({"n", "start", "exit", "end", "record"}), w)
        rec = g.get("record")
        gates.append(
            Gate(
                whole(g, "n", w),
                num(g, "start", w),
                opt_whole(g, "exit", w),
                opt_num(g, "end", w),
                None if rec is None else expand_repo(gate_row(rec)),
            )
        )
    tries: list[Try] = []
    lever_keys = {"case", "try", "start", "exit", "end", "peak_mib", "cpu_s", "overlap_ticks"}
    lever_keys.add("dirty")
    for x in items(d.get("levers"), w):
        t = obj(x, frozenset(lever_keys), w)
        dirty = t.get("dirty")
        tries.append(
            Try(
                text(t, "case", w),
                whole(t, "try", w),
                num(t, "start", w),
                opt_whole(t, "exit", w),
                opt_num(t, "end", w),
                opt_whole(t, "peak_mib", w),
                opt_num(t, "cpu_s", w),
                texts(t.get("overlap_ticks"), w),
                dirty if isinstance(dirty, str) else "",
            )
        )
    kinds = frozenset({KEPT, *SNAPSHOT_KINDS})
    before = {k: expanded(texts(v, w)) for k, v in obj(d.get("before"), kinds, w).items()}
    after = {k: expanded(texts(v, w)) for k, v in obj(d.get("after"), kinds, w).items()}
    new = {k: [x for x in v if x not in before.get(k, [])] for k, v in after.items()}
    pids, paths = own_evidence(raw)
    units = tuple(f"beside-{t.case}-try{t.attempt}-" for t in tries)
    left, _ = attribute(new, pids, paths, units)
    void = path.parent / "void.txt"
    return Kept(
        path,
        text(d, "start", w),
        text(d, "head", w),
        tuple(texts(d.get("cases"), w)),
        tuple(gates),
        tuple(tries),
        left,
        void.read_text().strip().split("\n")[0] if void.is_file() else "",
        frozenset(
            int(m)
            for m in re.findall(
                r"^not void: try (\d+)$", void.read_text() if void.is_file() else "", re.MULTILINE
            )
        ),
    )


def kept_runs() -> list[Kept]:
    return sorted((kept(f) for f in (HERE / "runs").glob("*/run.json")), key=lambda k: k.start)


# The verdict (ruling #1394, a, b, c).


@dataclass(frozen=True)
class Seen:
    """One gate's time for the item: alone (a window gate) or beside (a try's)."""

    row: GateRow
    item_s: float
    item_cpu_s: float
    label: str


def spread(xs: list[float]) -> str:
    if not xs:
        return "none"
    return f"median {statistics.median(xs):.1f}, max {max(xs):.1f}"


@dataclass(frozen=True)
class Verdict:
    case: Case
    passed: bool
    status: str
    lines: list[str]


def verdict(case: Case, main_ref: str, controls_n: int, runs: list[Kept]) -> Verdict:  # noqa: C901, PLR0912, PLR0915  one rule, read top to bottom
    void = [k for k in runs if case.name in k.cases and k.void]
    mine = [k for k in runs if case.name in k.cases and not k.void]
    fam = case.family or "(unmarked)"
    if not mine:
        status = f"not proved: no kept run in {HERE / 'runs'}"
        return Verdict(case, passed=False, status=status, lines=[f"### {case.name}: {status}"])
    rows, bad = check_runs()
    beside_keys = {(g.record.repo, g.record.start) for k in runs for g in k.gates if g.record}
    first = mine[0].start
    on_main = set(git("rev-list", main_ref).split())
    main_sha = git("rev-parse", main_ref)
    window: list[Seen] = []
    for r in reversed(rows):
        if len(window) == WINDOW:
            break
        green = r.tier == "full" and r.exit == 0 and (r.repo, r.start) not in beside_keys
        if green and r.start < first and r.head in on_main and (it := r.item(case.new)):
            window.append(Seen(r, it[0], it[1], "main"))
    newest = mine[-1]
    tree_repo = next((g.record.repo for g in newest.gates if g.record), None)
    controls: list[Seen] = []
    for r in reversed(rows):
        if len(controls) == controls_n:
            break
        same = r.repo == tree_repo and r.head == newest.head
        green = r.tier == "full" and r.exit == 0 and (r.repo, r.start) not in beside_keys
        if same and green and (it := r.item(case.new)):
            controls.append(Seen(r, it[0], it[1], "control"))
    alone = window + controls
    lo = min((s.item_s for s in alone), default=None)
    hi = max((s.item_s for s in alone), default=None)
    why: list[str] = []
    outside: list[str] = []
    faster: list[str] = []
    beside: list[Seen] = []
    tries_lines: list[str] = []
    overlap = 0  # tries with overlap seen: the only beside measurements (measurement fix, #1396)
    red: list[str] = []  # a real red try: its lever or a gate beside it not green (#1402)
    clean = 0  # tries with overlap seen, their lever and every gate beside green
    for k in mine:
        left = [f"{n}: {', '.join(v)}" for n, v in k.leftovers.items() if v and n != KEPT]
        if left:
            why.append(f"{k.path.parent.name} left {'; '.join(left)}")
        for t in (t for t in k.tries if t.case == case.name):
            name = f"{k.path.parent.name} try {t.attempt}"
            measured = bool(t.overlap_ticks)
            overlap += measured
            green = t.exit == 0 and not t.dirty
            if t.exit != 0:
                red.append(f"{name}: lever exit {t.exit}")
            if t.peak_mib is None:
                why.append(f"{name}: no peak memory")
            if t.dirty:
                why.append(f"{name}: the proof tree dirty at its end")
            end = t.end or now()
            near = [g for g in k.gates if g.start < end and (g.end or now()) > t.start]
            if not near:
                why.append(f"{name}: no gate beside")
                green = False
            cells: list[str] = []
            for g in near:
                it = g.record.item(case.new) if g.record else None
                if g.exit != 0:
                    red.append(f"{name}: gate {g.n} exit {g.exit}")
                    green = False
                if g.record is None or it is None:
                    why.append(f"{name}: gate {g.n} holds no time for the item")
                    green = False
                    continue
                if measured:
                    beside.append(Seen(g.record, it[0], it[1], name))
                    if hi is not None and it[0] > hi:
                        outside.append(f"{name} gate {g.n}: {it[0]:.1f} s")
                    elif lo is not None and it[0] < lo:
                        faster.append(f"{name} gate {g.n}: {it[0]:.1f} s")
                cells.append(
                    f"gate {g.n} exit {g.exit}, item {it[0]:.1f} s, cpu {it[1]:.1f} s, "
                    f"wall {g.record.total_s:.0f} s"
                )
            clean += measured and green
            tries_lines.append(
                f"- {name}: lever exit {t.exit}, {iso(t.start)} to {iso(end)}, cpu {t.cpu_s} s, "
                f"peak {t.peak_mib} MiB, overlap {len(t.overlap_ticks)} ticks; "
                + ("; ".join(cells) or "no gate")
                + ("" if measured else "; no overlap: excluded, no beside measurement")
            )
    if len(window) < WINDOW:
        why.append(f"window holds {len(window)} main gates, not {WINDOW}")
    if len(controls) < controls_n:
        why.append(f"{len(controls)} same-tree controls, not {controls_n}")
    if clean < MIN_OVERLAPPING and not red:  # a red try's own rule already names its count
        why.append(
            f"{clean} overlapping tries of the {MIN_OVERLAPPING} wanted "
            "(overlap seen, lever and every gate beside green; minimum of three, 2026-12-03)"
        )
    for k in void:  # void (director's ruling, #1396): listed with its times, judged by nothing
        for t in (t for t in k.tries if t.case == case.name):
            name = f"{k.path.parent.name} try {t.attempt}"
            times = f"{iso(t.start)} to {iso(t.end or t.start)}"
            gates = "; ".join(f"gate {g.n} exit {g.exit}" for g in k.gates)
            if t.attempt in k.not_void:  # its lever still judged; its gates void
                if t.exit != 0:
                    red.append(f"{name}: lever exit {t.exit}")
                tries_lines.append(
                    f"- {name}: not void (lever judged): lever exit {t.exit}, {times}, "
                    f"overlap {len(t.overlap_ticks)} ticks; gates void ({k.void}): {gates}"
                )
                continue
            tries_lines.append(
                f"- {name}: void: {k.void}; lever exit {t.exit}, {times}, "
                f"overlap {len(t.overlap_ticks)} ticks; {gates}"
            )
    if outside:
        status = f"{OUT}: item beside {', '.join(outside)} above the window {lo:.1f} to {hi:.1f} s"
    elif red and clean < CLEAN_AFTER_RED:
        status = (
            f"not proved: a red try ({'; '.join(red)}): runs only with the heavy slot free unless "
            f"{CLEAN_AFTER_RED} clean overlapping tries pass (#1402); clean overlapping tries "
            f"{clean}" + "".join(f"; {w}" for w in why)
        )
    elif overlap == 0:
        status = "no verdict yet: no try with overlap seen" + "".join(f"; {w}" for w in why)
    elif why:
        status = "not proved: " + "; ".join(why)
    else:
        status = "pass"
    passed = status == "pass"
    if passed:
        status += f" on {clean} overlapping tries"
    if red and passed:
        status += f"; {clean} clean overlapping tries beside the red ({'; '.join(red)})"
    if faster:
        status += f"; faster beside: {', '.join(faster)} below the window's min {lo:.1f} s"
    lines = [
        f"### {case.name} (family {fam}): {status}",
        "",
        f"Window: {len(window)} full green gates on {main_ref} ({main_sha[:8]}) before "
        f"{first}, plus {len(controls)} same-tree controls; tries with overlap {overlap}; range "
        + (f"{lo:.1f} to {hi:.1f} s" if lo is not None and hi is not None else "none")
        + (f"; {bad} check-runs lines of no known shape skipped" if bad else "")
        + (f". Not proved by itself as well: {'; '.join(why)}" if why and outside else "")
        + ".",
        "",
        "| measure | alone (window): median, max | beside: median, max |",
        "| --- | --- | --- |",
        f"| item s | {spread([s.item_s for s in alone])} | {spread([s.item_s for s in beside])} |",
        (
            f"| item cpu s | {spread([s.item_cpu_s for s in alone])} | "
            f"{spread([s.item_cpu_s for s in beside])} |"
        ),
        (
            f"| gate wall s | {spread([s.row.total_s for s in alone])} | "
            f"{spread([s.row.total_s for s in beside])} |"
        ),
        "",
        "Beside tries:",
        *tries_lines,
        "",
        "Window gates (start, repo, head, item s, item cpu s):",
        *(
            f"- {s.label} {s.row.start} {Path(s.row.repo).name} {(s.row.head or '-')[:8]} "
            f"{s.item_s:.1f} {s.item_cpu_s:.1f}"
            for s in alone
        ),
    ]
    return Verdict(case, passed, status, lines)


# The run.


def hold_slot() -> subprocess.Popen[str]:
    """The heavy slot held by this process for its life (octo-feather-slot --help, hold)."""
    while True:
        p = subprocess.Popen(
            ["octo-feather-slot", "hold", "--kind", "heavy", "--items", "999"],  # noqa: S607
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        line = p.stdout.readline().strip() if p.stdout else ""
        say(f"slot: {line}")
        if line.startswith(("held:", "nested:", "free:")):
            return p
        p.wait()
        if stopping.wait(60):
            sys.exit("beside: stopped while waiting for the heavy slot")


def procs() -> dict[int, tuple[int, list[str]]]:
    """Every process: pid -> (ppid, argv)."""
    out: dict[int, tuple[int, list[str]]] = {}
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            stat = (d / "stat").read_text()
            argv = (d / "cmdline").read_bytes().decode(errors="replace").split("\0")
        except OSError:
            continue
        ppid = int(stat.rpartition(")")[2].split()[1])
        out[int(d.name)] = (ppid, [a for a in argv if a])
    return out


def side(pid: int, table: dict[int, tuple[int, list[str]]], roots: dict[int, str]) -> str:
    seen: set[int] = set()
    while pid > 1 and pid not in seen:
        if pid in roots:
            return roots[pid]
        seen.add(pid)
        pid = table.get(pid, (0, []))[0]
    return "other"


SNAPSHOT_KINDS = ("scratch dirs", "slot records", "units", "processes")


def probed(argv: list[str], probes: list[str]) -> bool:
    """An argument ending in a probe's PATH, followed by its ARG when it names one."""
    for p in probes:
        path, _, arg = p.partition(" ")
        for i, a in enumerate(argv):
            if a.endswith(path) and (not arg or argv[i + 1 : i + 2] == [arg]):
                return True
    return False


def snapshot(common: Path, probes: list[str], cases: list[str]) -> dict[str, list[str]]:
    """What a lever or a test could leave behind, by kind; KEPT is no leftover."""
    scratch = sorted(str(p) for p in (common / "octo-feather").glob("parity-kit-*"))
    for pat in ("parity-mise-state-*", "lever-old-*", "lever-items-*"):
        scratch += sorted(str(p) for p in TMP.glob(pat))
    units = subprocess.run(
        ["systemctl", "--user", "list-units", "--all", "--plain", "--no-legend"],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split("\n")
    me = os.getpid()
    ps = [
        f"{pid} {' '.join(argv)[:200]}"
        for pid, (_, argv) in procs().items()
        if pid != me and (any("parity-kit-" in a for a in argv) or probed(argv, probes))
    ]
    return {
        KEPT: sorted(str(p) for c in cases for p in TMP.glob(f"parity-{c}-*")),
        "scratch dirs": scratch,
        "slot records": sorted(record(p) for p in (STATE / "slots").glob("*.run.json")),
        "units": sorted(u.split()[0] for u in units if u.strip()),
        "processes": sorted(ps),
    }


def record(p: Path) -> str:
    """A slot record as the snapshot names it: its path, and the pid it holds (its owner)."""
    try:
        d = cast("object", json.loads(p.read_text()))
    except (OSError, ValueError):  # gone, or half written: named by its path alone
        return str(p)
    pid = cast("dict[str, object]", d).get("pid") if isinstance(d, dict) else None
    return f"{p} pid {pid}" if isinstance(pid, int) else str(p)


def tree_refs(pid: int, argv: list[str]) -> set[str]:
    """The scratch paths a process uses: in its cwd, argv or environment."""
    words = list(argv)
    with contextlib.suppress(OSError):
        words.append(str(Path(f"/proc/{pid}/cwd").readlink()))
    with contextlib.suppress(OSError):
        words += Path(f"/proc/{pid}/environ").read_bytes().decode(errors="replace").split("\0")
    return {m for word in words for m in SCRATCH.findall(word)}


def scope_stats(out: Path, t: Try, name: str) -> None:
    peak = out / f"{name}.peak"
    if peak.is_file() and peak.read_text().strip().isdigit():
        t.peak_mib = round(int(peak.read_text()) / 2**20)
    cpu = out / f"{name}.cpu"
    if cpu.is_file() and (m := re.search(r"^usage_usec (\d+)", cpu.read_text(), re.MULTILINE)):
        t.cpu_s = round(int(m.group(1)) / 1e6, 1)


MARK = '{} = "{}"  # beside.py proof commit only (--family): never on a branch\n'


def tree_state(tree: Path) -> str:
    """TREE's git status and diff: empty when clean."""
    status = git("status", "--porcelain", cwd=tree)
    return f"{status}\n{git('diff', 'HEAD', cwd=tree)}".strip() if status else ""


def proof_tree(src: Path, family: str | None, marks: list[str]) -> Path:
    """The detached proof worktree of SRC's HEAD (director's terms, #1396), created or taken: one
    nobody edits while a run goes. Refused (exit 2) when it is dirty. MARKS: cases given
    `e2e_family = FAMILY` in one proof commit on HEAD, its identity and dates fixed, so the same
    marks on the same HEAD are the same commit, and its same-tree controls count again."""
    # Beside SRC, not under the common dir: a gate item quotes kit paths cut at 120 characters
    # (scripts/eval_grading.py show; tests/gate/kit/test_qa_grading.py::test_qa_rt), so a long
    # kit path fails it.
    tree = src.parent / f"{src.name}-proof"
    head = git("rev-parse", "HEAD", cwd=src)
    if not tree.is_dir():
        git("worktree", "add", "-q", "--detach", str(tree), head, cwd=src)
    elif dirty := tree_state(tree):
        print(f"beside: refused: the proof tree {tree} is dirty:\n{dirty}")  # noqa: T201
        sys.exit(2)
    git("checkout", "-q", "--detach", head, cwd=tree)
    todo = sorted(m for m in set(marks) if load_case(tree, m).family is None)
    if todo:
        if not family:
            sys.exit(f"beside: {', '.join(todo)} unmarked at {head[:8]}: name --family")
        mark = MARK.format("e2e_family", family).replace("\\", "\\\\")
        for m in todo:
            f = tree / "tests" / "parity" / m / "case.toml"
            f.write_text(
                re.sub(
                    r"^(new = .*\n)", r"\g<1>" + mark, f.read_text(), count=1, flags=re.MULTILINE
                )
            )
        date = git("log", "-1", "--format=%cI", head, cwd=src)
        ident = {"GIT_AUTHOR_NAME": "beside", "GIT_AUTHOR_EMAIL": "beside@t"}
        ident |= {"GIT_COMMITTER_NAME": "beside", "GIT_COMMITTER_EMAIL": "beside@t"}
        ident |= {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        # Owners: none: the gate's check-owner-field reads every commit's message.
        msg = f"beside: proof marks {family}: {' '.join(todo)}\n\nOwners: none"
        subprocess.run(
            ["git", "-c", "commit.gpgsign=false", "commit", "-qam", msg, "--no-verify"],  # noqa: S607
            cwd=tree,
            env=os.environ | ident,
            check=True,
        )
    # The gate's static checks run with --no-sync, and mise trusts each config by its path.
    for cmd in (["uv", "sync", "--locked", "--offline", "--quiet"], ["mise", "trust", "-q"]):
        subprocess.run(cmd, cwd=tree, check=True)
    if dirty := tree_state(tree):
        print(f"beside: refused: the proof tree {tree} is dirty after its set-up:\n{dirty}")  # noqa: T201
        sys.exit(2)
    return tree


class Run:
    def __init__(self, args: argparse.Namespace, cases: list[Case], tree: Path) -> None:
        self.root = tree
        self.common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
        self.cases = cases
        probe = cast("list[str] | None", args.probe)
        self.probes = probe or sorted({"/" + c.old.partition("::")[0] for c in cases})
        out = cast("Path | None", args.out)
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        self.rec = out or HERE / "runs" / stamp  # run.json, committed
        self.out = RAW / self.rec.name  # the raw logs, never committed
        self.max_gates = cast("int", args.max_gates)
        self.tries = cast("int", args.tries)
        self.controls = cast("int", args.controls)
        self.gates: list[Gate] = []
        self.levers: list[Try] = []
        self.roots: dict[int, str] = {}  # pid -> "gate N" | "lever CASE-tryK"
        self.levers_done = threading.Event()
        self.gate_started = threading.Event()
        self.children: list[subprocess.Popen[bytes]] = []
        self.ticks: list[tuple[str, list[str]]] = []

    def spawn(self, cmd: list[str], log: Path) -> subprocess.Popen[bytes]:
        with log.open("wb") as f:
            p = subprocess.Popen(
                cmd, cwd=self.root, stdout=f, stderr=subprocess.STDOUT, start_new_session=True
            )
        self.children.append(p)
        return p

    def missing_controls(self) -> int:
        rows, _ = check_runs()
        head = git("rev-parse", "HEAD", cwd=self.root)
        beside = {(g.record.repo, g.record.start) for k in kept_runs() for g in k.gates if g.record}
        have = [
            r
            for r in rows
            if r.repo == str(self.root)
            and r.head == head
            and r.tier == "full"
            and r.exit == 0
            and (r.repo, r.start) not in beside
        ]
        return max(0, self.controls - len(have))

    def control_gates(self) -> None:
        for n in range(1, self.missing_controls() + 1):
            if stopping.is_set():
                return
            say(f"control {n}: `just check` alone")
            rc = self.spawn(["just", "check"], self.out / f"control-{n}.log").wait()
            say(f"control {n}: exit {rc}")

    def gate_loop(self) -> None:
        n = 0
        while n < self.max_gates and not self.levers_done.is_set() and not stopping.is_set():
            n += 1
            g = Gate(n, now())
            p = self.spawn(["just", "check"], self.out / f"gate-{n}.log")
            self.roots[p.pid] = f"gate {n}"
            self.gates.append(g)
            self.gate_started.set()
            say(f"gate {n}: started (pid {p.pid})")
            g.exit = p.wait()
            g.end = now()
            say(f"gate {n}: exit {g.exit}, {g.end - g.start:.0f} s")
        self.gate_started.set()

    def gate_running(self) -> bool:
        return bool(self.gates) and self.gates[-1].end is None

    def lever_loop(self) -> None:
        self.gate_started.wait()
        for c in self.cases:
            for k in range(1, self.tries + 1):
                if stopping.is_set():
                    break
                name = f"{c.name}-try{k}"
                t = Try(c.name, k, now())
                cmd = [
                    *("systemd-run", "--user", "--scope", "-q", "-p", "MemoryAccounting=yes"),
                    f"--unit=beside-{name}-{os.getpid()}",
                    *("--", "sh", "-c", LEVER_SH, "_", c.name, str(self.out / name)),
                ]
                p = self.spawn(cmd, self.out / f"{name}.lever.log")
                self.roots[p.pid] = f"lever {name}"
                say(f"lever {name}: started (pid {p.pid})")
                t.exit = p.wait()
                t.end = now()
                scope_stats(self.out, t, name)
                t.dirty = tree_state(self.root)
                if t.dirty:
                    say(f"lever {name}: failed: the proof tree dirty at its end:\n{t.dirty}")
                t.overlap_ticks = [
                    at
                    for at, sides in self.ticks
                    if f"lever {name}" in sides and any(s.startswith("gate") for s in sides)
                ]
                self.levers.append(t)
                say(
                    f"lever {name}: exit {t.exit}, {t.end - t.start:.0f} s, "
                    f"overlap {len(t.overlap_ticks)} ticks, peak {t.peak_mib} MiB"
                )
                more = self.gate_running() or len(self.gates) < self.max_gates
                if t.overlap_ticks or t.exit not in {0, 1} or not more:
                    break
        self.levers_done.set()

    def sampler(self) -> None:
        with (self.out / "sampler.log").open("w") as log:
            while not stopping.is_set() and not (
                self.levers_done.is_set() and not self.gate_running()
            ):
                t = now()
                table = procs()
                sides: dict[str, list[int]] = {}
                own_pids: list[int] = []
                own_paths: set[str] = set()
                for pid, (_, argv) in table.items():
                    where = side(pid, table, self.roots)
                    if probed(argv, self.probes):
                        sides.setdefault(where, []).append(pid)
                    if where.startswith("lever"):
                        own_pids.append(pid)
                        own_paths |= tree_refs(pid, argv)
                mem = re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())
                self.ticks.append((iso(t), sorted(sides)))
                tick = {
                    "t": iso(t),
                    "sides": sorted(sides),
                    "pids": sides,
                    "mem_avail_mib": int(mem.group(1)) // 1024 if mem else None,
                    "load1": os.getloadavg()[0],
                    "own": {"pids": sorted(own_pids), "paths": sorted(own_paths)},
                }
                log.write(json.dumps(tick) + "\n")
                log.flush()
                time.sleep(max(0.0, 1 - (now() - t)))

    def records(self) -> None:
        """Each gate's own line in check-runs.jsonl: this tree's full run it started."""
        rows, _ = check_runs()
        for g in self.gates:
            end = iso(g.end or now())
            g.record = next(
                (
                    r
                    for r in rows
                    if r.repo == str(self.root)
                    and r.tier == "full"
                    and iso(g.start - 2) <= r.start <= end
                ),
                None,
            )

    def stop_children(self) -> None:
        for p in self.children:
            if p.poll() is None:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGTERM)
        for p in self.children:
            try:
                p.wait(timeout=120)
            except subprocess.TimeoutExpired:  # noqa: PERF203  one wait per child, a few
                os.killpg(p.pid, signal.SIGKILL)

    def main(self) -> None:
        self.rec.mkdir(parents=True, exist_ok=False)
        self.out.mkdir(parents=True, exist_ok=False)
        start = now()
        names = " ".join(c.name for c in self.cases)
        say(
            f"beside: out {self.rec}, raw logs {self.out}; cases {names}; "
            f"probes {' '.join(self.probes)}"
        )
        slot = hold_slot()
        work: tuple[Callable[[], None], ...] = (self.gate_loop, self.lever_loop, self.sampler)
        threads = [threading.Thread(target=f, daemon=True) for f in work]
        before: dict[str, list[str]] = {}
        try:
            self.control_gates()
            before = snapshot(self.common, self.probes, [c.name for c in self.cases])
            for t in threads:
                t.start()
            while any(t.is_alive() for t in threads) and not stopping.is_set():
                for t in threads:
                    t.join(timeout=1)
        finally:
            stopping.set()
            self.stop_children()
            if slot.stdin:
                slot.stdin.close()
            slot.wait()
        time.sleep(2)
        after = snapshot(self.common, self.probes, [c.name for c in self.cases])
        new = {k: [x for x in v if x not in before.get(k, [])] for k, v in after.items()}
        pids, paths = own_evidence(self.out)
        units = tuple(f"beside-{t.case}-try{t.attempt}-" for t in self.levers)
        leftovers, load = attribute(new, pids, paths, units)
        self.records()
        run = {
            "start": iso(start),
            "head": git("rev-parse", "HEAD", cwd=self.root),
            "dirty": git("status", "--porcelain", cwd=self.root),
            "cases": [c.name for c in self.cases],
            "probes": self.probes,
            "gates": [g.json() for g in self.gates],
            "levers": [t.json() for t in self.levers],
            "before": before,
            "after": after,
            "leftovers": leftovers,
            "load": load,
        }
        run["logs"] = raw_logs(self.out)
        (self.rec / "run.json").write_text(json.dumps(run, indent=1) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mode", choices=["run", "verdict"])
    ap.add_argument("case", nargs="+")
    ap.add_argument("--main", default="origin/main")
    ap.add_argument("--controls", type=int, default=2)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--max-gates", type=int, default=12)
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--probe", action="append")
    ap.add_argument("--family")
    ap.add_argument("--mark", action="append", default=[])
    args = ap.parse_args()
    root = Path(git("rev-parse", "--show-toplevel"))
    cases = [load_case(root, c) for c in cast("list[str]", args.case)]
    main_ref = cast("str", args.main)
    controls = cast("int", args.controls)

    def judge() -> list[Verdict]:
        runs = kept_runs()
        return [verdict(c, main_ref, controls, runs) for c in cases]

    if cast("str", args.mode) == "run":
        if gone := [v for v in judge() if v.status.startswith(OUT)]:
            for v in gone:
                print(f"beside: refused: {v.case.name}: {v.status} (ruling #1394, c)")  # noqa: T201
            return 2

        def on_signal(signum: int, _frame: object) -> None:
            stopping.set()
            say(f"beside: {signal.Signals(signum).name}: stopping the gates and the lever")

        signal.signal(signal.SIGTERM, on_signal)
        signal.signal(signal.SIGINT, on_signal)
        marks = [c.name for c in cases] + cast("list[str]", args.mark)
        tree = proof_tree(root, cast("str | None", args.family), marks)
        Run(args, [load_case(tree, c.name) for c in cases], tree).main()
    verdicts = judge()
    for v in verdicts:
        print("\n".join(v.lines) + "\n")  # noqa: T201
    return 0 if all(v.passed for v in verdicts) else 1


if __name__ == "__main__":
    sys.exit(main())
