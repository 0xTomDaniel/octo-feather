#!/usr/bin/env python3
"""E2e family proof run (#1394; rule #1369, tests/parity/lever.py --help, E2e families; the test:
director's ruling on #1394, evidence/gh1393/e2e-families.md, The test). It rebuilds gh1343's
uncommitted beside.sh, more-gates.sh, sampler and table.py (evidence/gh1343/e2e-families.md, How
it was run) as one stdlib script. Run it from the repo root of the tree under test.

  evidence/gh1393/beside.py run [--main REF] [--controls N] [--max-gates N] [--tries N]
                                [--probe S] [--out DIR] CASE...
  evidence/gh1393/beside.py verdict [--main REF] [--controls N] CASE...

run, in order:
  0. Refused for a CASE already recorded outside the window (its verdict below, from its kept
     runs): it is never rerun until it fits (ruling #1394, c).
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
     is refused), then the verdict of its cases, as `verdict` prints it.
  The case must carry `e2e_family` while it runs (uncommitted is enough: the lever reads the
  tree); unmarked, its lever starts it only while no run holds the heavy slot (lever --help, E2e
  families), and this run holds that slot throughout, so it never starts. SIGINT or SIGTERM
  stops the gates and the lever (SIGTERM to their process groups: the lever cleans up, its
  --help, Stopping), releases the slot and still writes run.json. Smoke: --controls 0
  --max-gates 1 --tries 1.

verdict: computed from every kept run of each CASE (runs/*/run.json) and the gate's own record,
~/.local/state/octo-feather/check-runs.jsonl, by exactly this rule (ruling #1394, a):
  window   the CASE's gate item (`new` in case.toml: an exact pytest id, or a file: its items
           summed) in the 30 newest full green gates on main (head reachable from --main, default
           origin/main) started before the CASE's first kept run, plus the --controls (default 2)
           newest same-tree alone gates (repo and head of its newest kept run, no kept run's
           gate). Its range is their min to max item time; each gate is named.
  pass     every lever try exits 0 (parity holds), every gate overlapping a try exits 0 and
           holds the item, overlap was seen, every kept run left nothing behind and recorded its
           peak memory, the window is whole (30 and the controls), and every beside item time is
           inside the range.
  not proved beside a full gate: runs only with the heavy slot free
           a beside item time outside the range, above or below it (c): `run` refuses the CASE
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
import json
import os
import re
import signal
import statistics
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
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
# A case outside the window (ruling #1394, c): its route since #1399.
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


def git(*a: str) -> str:
    return subprocess.run(
        ["git", *a],  # noqa: S607  git from PATH, as every kit script runs it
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
        """NEW's time and CPU in this run (a file: its items summed); None without it."""
        hit = [s for s in self.steps if s.node == new or (s.node or "").startswith(new + "::")]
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


RUN_KEYS = frozenset(
    {"start", "head", "dirty", "cases", "probes", "gates", "levers", "before", "after"}
    | {"leftovers", "load", "alone", "verdicts"}  # written for the record, recomputed (kept)
)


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


def kept(path: Path) -> Kept:
    w = str(path)
    d = obj(cast("object", json.loads(path.read_text())), RUN_KEYS, w)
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
                None if rec is None else gate_row(rec),
            )
        )
    tries: list[Try] = []
    lever_keys = {"case", "try", "start", "exit", "end", "peak_mib", "cpu_s", "overlap_ticks"}
    for x in items(d.get("levers"), w):
        t = obj(x, frozenset(lever_keys), w)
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
            )
        )
    kinds = frozenset({KEPT, *SNAPSHOT_KINDS})
    before = {k: texts(v, w) for k, v in obj(d.get("before"), kinds, w).items()}
    after = {k: texts(v, w) for k, v in obj(d.get("after"), kinds, w).items()}
    new = {k: [x for x in v if x not in before.get(k, [])] for k, v in after.items()}
    pids, paths = own_evidence(path.parent)
    units = tuple(f"beside-{t.case}-try{t.attempt}-" for t in tries)
    left, _ = attribute(new, pids, paths, units)
    return Kept(
        path,
        text(d, "start", w),
        text(d, "head", w),
        tuple(texts(d.get("cases"), w)),
        tuple(gates),
        tuple(tries),
        left,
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
    mine = [k for k in runs if case.name in k.cases]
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
    beside: list[Seen] = []
    tries_lines: list[str] = []
    overlap = 0
    for k in mine:
        left = [f"{n}: {', '.join(v)}" for n, v in k.leftovers.items() if v and n != KEPT]
        if left:
            why.append(f"{k.path.parent.name} left {'; '.join(left)}")
        for t in (t for t in k.tries if t.case == case.name):
            name = f"{k.path.parent.name} try {t.attempt}"
            overlap += len(t.overlap_ticks)
            if t.exit != 0:
                why.append(f"{name}: lever exit {t.exit}")
            if t.peak_mib is None:
                why.append(f"{name}: no peak memory")
            end = t.end or now()
            near = [g for g in k.gates if g.start < end and (g.end or now()) > t.start]
            if not near:
                why.append(f"{name}: no gate beside")
            cells: list[str] = []
            for g in near:
                it = g.record.item(case.new) if g.record else None
                if g.exit != 0:
                    why.append(f"{name}: gate {g.n} exit {g.exit}")
                if g.record is None or it is None:
                    why.append(f"{name}: gate {g.n} holds no time for the item")
                    continue
                beside.append(Seen(g.record, it[0], it[1], name))
                if lo is not None and hi is not None and not lo <= it[0] <= hi:
                    outside.append(f"{name} gate {g.n}: {it[0]:.1f} s")
                cells.append(
                    f"gate {g.n} exit {g.exit}, item {it[0]:.1f} s, cpu {it[1]:.1f} s, "
                    f"wall {g.record.total_s:.0f} s"
                )
            tries_lines.append(
                f"- {name}: lever exit {t.exit}, {iso(t.start)} to {iso(end)}, cpu {t.cpu_s} s, "
                f"peak {t.peak_mib} MiB, overlap {len(t.overlap_ticks)} ticks; "
                + ("; ".join(cells) or "no gate")
            )
    if overlap == 0:
        why.append("no overlap seen")
    if len(window) < WINDOW:
        why.append(f"window holds {len(window)} main gates, not {WINDOW}")
    if len(controls) < controls_n:
        why.append(f"{len(controls)} same-tree controls, not {controls_n}")
    if outside:
        status = (
            f"{OUT}: item beside {', '.join(outside)} outside the window {lo:.1f} to {hi:.1f} s"
        )
    elif why:
        status = "not proved: " + "; ".join(why)
    else:
        status = "pass"
    lines = [
        f"### {case.name} (family {fam}): {status}",
        "",
        f"Window: {len(window)} full green gates on {main_ref} ({main_sha[:8]}) before "
        f"{first}, plus {len(controls)} same-tree controls; range "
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
    return Verdict(case, status == "pass", status, lines)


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


class Run:
    def __init__(self, args: argparse.Namespace, cases: list[Case]) -> None:
        self.root = Path(git("rev-parse", "--show-toplevel"))
        self.common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
        self.cases = cases
        probe = cast("list[str] | None", args.probe)
        self.probes = probe or sorted({"/" + c.old.partition("::")[0] for c in cases})
        out = cast("Path | None", args.out)
        self.out = out or HERE / "runs" / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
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
        head = git("rev-parse", "HEAD")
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
        self.out.mkdir(parents=True, exist_ok=False)
        start = now()
        names = " ".join(c.name for c in self.cases)
        say(f"beside: out {self.out}; cases {names}; probes {' '.join(self.probes)}")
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
            "head": git("rev-parse", "HEAD"),
            "dirty": git("status", "--porcelain"),
            "cases": [c.name for c in self.cases],
            "probes": self.probes,
            "gates": [g.json() for g in self.gates],
            "levers": [t.json() for t in self.levers],
            "before": before,
            "after": after,
            "leftovers": leftovers,
            "load": load,
        }
        (self.out / "run.json").write_text(json.dumps(run, indent=1) + "\n")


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
        Run(args, cases).main()
    verdicts = judge()
    for v in verdicts:
        print("\n".join(v.lines) + "\n")  # noqa: T201
    return 0 if all(v.passed for v in verdicts) else 1


if __name__ == "__main__":
    sys.exit(main())
