#!/usr/bin/env python3
"""E2e family proof run (#1394; rule #1369, tests/parity/lever.py --help, E2e families): each
parity CASE under `tests/parity/lever.py --background` while full `just check` gates run back to
back beside it, in the tree it is started from (the repo root). It rebuilds gh1343's uncommitted
beside.sh, more-gates.sh, sampler and table.py (evidence/gh1343/e2e-families.md, How it was run)
as one script: stdlib only, every run its own output dir, nothing outside it written but what the
gates and levers write themselves.

  evidence/gh1393/beside.py [--out DIR] [--max-gates N] [--tries N] [--alone N] [--probe S] CASE...

What it does, in order:
  1. The heavy slot: `octo-feather-slot hold --kind heavy --items 999`, its stdin kept open for
     the whole run, so every gate below runs nested under it (octo-feather-slot --help, hold). On
     a refusal (the lane queued) it asks again every 60 s until held.
  2. A snapshot of what a lever or a test could leave: parity-kit-* in the git common dir's
     octo-feather/, parity-mise-state-*, lever-old-*, lever-items-* in the temp dir, the slots
     dir's *.run.json, the user's systemd units, processes naming parity-kit- or a probe.
  3. Gates: `just check` back to back (gate-N.log), until every case is done, the gate running
     then let finish; at most --max-gates (default 12).
  4. Levers, one at a time, the first once gate 1 has started: each CASE as
       systemd-run --user --scope -p MemoryAccounting=yes -- sh -c 'lever.py --background CASE;
       memory.peak and cpu.stat of the scope read at exit'
     (CASE-tryK.lever.log). A try with no overlap seen (below) and a gate still running is
     repeated, up to --tries (default 3) tries per case.
  5. A sampler, every 1 s (sampler.log): each process whose argv has an argument ending in a
     probe (default: each case's old test path, before any ::item, e.g. tests/spend-ledger.sh),
     told to the gate or the lever side by its ancestors; plus MemAvailable and load. Overlap: a
     tick seeing the probe under both a gate and the lever.
  6. After the last gate: the snapshot again, and what is new in it is a leftover, but the
     lever's own log dirs (TMPDIR/parity-CASE-*, kept by design: lever --help), listed apart.
  7. Item times from ~/.local/state/octo-feather/check-runs.jsonl (the gate's own record):
     "alone" from the --alone (default 12) newest full green gates before the run holding the
     case's new item (`new` in case.toml: an exact pytest id, or a file: each item under it,
     summed), but those a gate of an earlier run here (runs/*/run.json) ran beside a lever;
     its noise is their min to max. "Beside" from each of this run's gates overlapping
     the lever try.
  8. run.json (every record) and table.md (one row per case) in the output dir; the rows printed.

Verdict: pass when the last try's lever exits 0, at least one gate overlaps it and every such gate
exits 0, overlap was seen, each beside item time is at most the alone maximum, and no leftover is
new. Else "not proved:" and each reason. The case must carry `e2e_family` (uncommitted is enough:
the lever reads the tree) for --background to run it at all; unmarked, the lever exits 3 and the
row says so.

Output dir: --out, else evidence/gh1393/runs/<UTC stamp>/ beside this file; a dir that exists is
refused. Safe to rerun: each run its own dir. SIGINT or SIGTERM stops the gate and the lever
(SIGTERM to their process groups: the lever cleans up after itself, --help, Stopping), releases the
slot and still writes the records. Smoke: --max-gates 1 --tries 1.
"""

import argparse
import json
import os
import re
import signal
import statistics
import subprocess
import sys
import threading
import time
import tomllib
from pathlib import Path

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "octo-feather"
TMP = Path(os.environ.get("TMPDIR") or "/tmp")
LEVER_SH = (
    'tests/parity/lever.py --background "$1"; rc=$?; '
    'cg="/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)"; '
    'cat "$cg/memory.peak" >"$2.peak"; cat "$cg/cpu.stat" >"$2.cpu"; exit $rc'
)
stopping = threading.Event()


def now() -> float:
    return time.time()


def iso(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def say(msg: str) -> None:
    print(f"{iso(now())} {msg}", flush=True)


def git(*a: str) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()


def hold_slot() -> subprocess.Popen[str]:
    """The heavy slot held by this process for its life (octo-feather-slot --help, hold)."""
    while True:
        p = subprocess.Popen(
            ["octo-feather-slot", "hold", "--kind", "heavy", "--items", "999"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        assert p.stdout is not None
        line = p.stdout.readline().strip()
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


KEPT = "log dirs, kept by the lever (--help)"


def snapshot(common: Path, probes: list[str], cases: list[str]) -> dict[str, list[str]]:
    """What a lever or a test could leave behind, by kind; KEPT is no leftover."""
    scratch = sorted(str(p) for p in (common / "octo-feather").glob("parity-kit-*"))
    for pat in ("parity-mise-state-*", "lever-old-*", "lever-items-*"):
        scratch += sorted(str(p) for p in TMP.glob(pat))
    records = sorted(str(p) for p in (STATE / "slots").glob("*.run.json"))
    units = subprocess.run(
        ["systemctl", "--user", "list-units", "--all", "--plain", "--no-legend"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split("\n")
    me = os.getpid()
    ps = [
        f"{pid} {' '.join(argv)[:200]}"
        for pid, (_, argv) in procs().items()
        if pid != me and any("parity-kit-" in a or any(a.endswith(p) for p in probes) for a in argv)
    ]
    return {
        KEPT: sorted(str(p) for c in cases for p in TMP.glob(f"parity-{c}-*")),
        "scratch dirs": scratch,
        "slot records": records,
        "units": sorted(u.split()[0] for u in units if u.strip()),
        "processes": sorted(ps),
    }


def item_seconds(steps: list[dict], new: str) -> tuple[float, float] | None:
    hit = [s for s in steps if s.get("node") == new or s.get("node", "").startswith(new + "::")]
    if not hit:
        return None
    return sum(s["seconds"] for s in hit), sum(s.get("cpu_s") or 0 for s in hit)


def gate_cost(r: dict) -> dict:
    """A gate record's wall and CPU (its items' cpu_s summed), in s."""
    cpu = sum(x.get("cpu_s") or 0 for x in r.get("steps") or [])
    return {"gate_s": r.get("total_s"), "gate_cpu_s": round(cpu, 1)}


def spread(xs: list[float]) -> str:
    if not xs:
        return "none"
    return f"median {statistics.median(xs):.0f}; {min(xs):.0f} to {max(xs):.0f}"


class Run:
    def __init__(self, args: argparse.Namespace) -> None:
        self.root = Path(git("rev-parse", "--show-toplevel"))
        self.common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
        self.cases = args.case
        self.toml = {}
        for c in self.cases:
            f = self.root / "tests" / "parity" / c / "case.toml"
            if not f.is_file():
                sys.exit(f"beside: no case {c}: no {f}")
            self.toml[c] = tomllib.loads(f.read_text())
        self.probes = args.probe or sorted(
            {"/" + t["old"].partition("::")[0] for t in self.toml.values()}
        )
        self.out = args.out or Path(__file__).resolve().parent / "runs" / time.strftime(
            "%Y%m%dT%H%M%SZ", time.gmtime()
        )
        self.out.mkdir(parents=True, exist_ok=False)
        self.max_gates, self.tries, self.alone_n = args.max_gates, args.tries, args.alone
        self.gates: list[dict] = []
        self.levers: list[dict] = []
        self.roots: dict[int, str] = {}  # pid -> "gate N" | "lever CASE tryK"
        self.levers_done = threading.Event()
        self.gate_started = threading.Event()
        self.children: list[subprocess.Popen[bytes]] = []
        self.ticks: list[dict] = []

    def spawn(self, cmd: list[str], log: Path) -> subprocess.Popen[bytes]:
        with log.open("wb") as f:
            p = subprocess.Popen(
                cmd, cwd=self.root, stdout=f, stderr=subprocess.STDOUT, start_new_session=True
            )
        self.children.append(p)
        return p

    def gate_loop(self) -> None:
        n = 0
        while n < self.max_gates and not self.levers_done.is_set() and not stopping.is_set():
            n += 1
            g = {"n": n, "start": now()}
            p = self.spawn(["just", "check"], self.out / f"gate-{n}.log")
            self.roots[p.pid] = f"gate {n}"
            self.gates.append(g)
            self.gate_started.set()
            say(f"gate {n}: started (pid {p.pid})")
            g["exit"] = p.wait()
            g["end"] = now()
            say(f"gate {n}: exit {g['exit']}, {g['end'] - g['start']:.0f} s")
        self.gate_started.set()

    def gate_running(self) -> bool:
        return bool(self.gates) and "end" not in self.gates[-1]

    def lever_loop(self) -> None:
        self.gate_started.wait()
        for c in self.cases:
            for k in range(1, self.tries + 1):
                if stopping.is_set():
                    break
                name = f"{c}-try{k}"
                r = {"case": c, "try": k, "start": now()}
                cmd = [
                    "systemd-run",
                    "--user",
                    "--scope",
                    "-q",
                    "-p",
                    "MemoryAccounting=yes",
                    f"--unit=beside-{name}-{os.getpid()}",
                    "--",
                    "sh",
                    "-c",
                    LEVER_SH,
                    "_",
                    c,
                    str(self.out / name),
                ]
                p = self.spawn(cmd, self.out / f"{name}.lever.log")
                self.roots[p.pid] = f"lever {name}"
                say(f"lever {name}: started (pid {p.pid})")
                r["exit"] = p.wait()
                r["end"] = now()
                r.update(self.scope_stats(name))
                r["overlap_ticks"] = [
                    t["t"]
                    for t in self.ticks
                    if f"lever {name}" in t["sides"]
                    and any(s.startswith("gate") for s in t["sides"])
                ]
                self.levers.append(r)
                say(
                    f"lever {name}: exit {r['exit']}, {r['end'] - r['start']:.0f} s, "
                    f"overlap {len(r['overlap_ticks'])} ticks, peak {r.get('peak_mib')} MiB"
                )
                more = self.gate_running() or len(self.gates) < self.max_gates
                if r["overlap_ticks"] or r["exit"] not in (0, 1) or not more:
                    break
        self.levers_done.set()

    def scope_stats(self, name: str) -> dict:
        d: dict = {}
        peak = self.out / f"{name}.peak"
        if peak.is_file() and peak.read_text().strip().isdigit():
            d["peak_mib"] = round(int(peak.read_text()) / 2**20)
        cpu = self.out / f"{name}.cpu"
        if cpu.is_file():
            m = re.search(r"^usage_usec (\d+)", cpu.read_text(), re.MULTILINE)
            if m:
                d["cpu_s"] = round(int(m.group(1)) / 1e6, 1)
        return d

    def sampler(self) -> None:
        with (self.out / "sampler.log").open("w") as log:
            while not stopping.is_set() and not (
                self.levers_done.is_set() and not self.gate_running()
            ):
                t = now()
                table = procs()
                sides: dict[str, list[int]] = {}
                for pid, (_, argv) in table.items():
                    if any(a.endswith(p) for a in argv for p in self.probes):
                        sides.setdefault(side(pid, table, self.roots), []).append(pid)
                mem = re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())
                tick = {
                    "t": iso(t),
                    "sides": sorted(sides),
                    "pids": sides,
                    "mem_avail_mib": int(mem.group(1)) // 1024 if mem else None,
                    "load1": os.getloadavg()[0],
                }
                self.ticks.append(tick)
                log.write(json.dumps(tick) + "\n")
                log.flush()
                time.sleep(max(0.0, 1 - (now() - t)))

    def check_runs(self) -> list[dict]:
        f = STATE / "check-runs.jsonl"
        rows = []
        for line in f.read_text().splitlines() if f.is_file() else []:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows

    def times(self, start: float) -> None:
        """Alone and beside item times from the gate's own record."""
        rows = self.check_runs()
        for g in self.gates:
            mine = [
                r
                for r in rows
                if r.get("repo") == str(self.root)
                and r.get("tier") == "full"
                and r.get("start", "") >= iso(g["start"] - 2)
                and r.get("start", "") <= iso(g.get("end", now()))
            ]
            g["record"] = mine[0] if mine else None
        beside = set()  # gates an earlier run of this script ran beside a lever: never "alone"
        for f in (Path(__file__).resolve().parent / "runs").glob("*/run.json"):
            for g in json.loads(f.read_text()).get("gates", []):
                if g.get("record"):
                    beside.add((g["record"].get("repo"), g["record"].get("start")))
        self.alone = {}
        for c, t in self.toml.items():
            got = []
            for r in reversed(rows):
                if (
                    r.get("tier") != "full"
                    or r.get("exit") != 0
                    or r.get("start", "") >= iso(start)
                    or (r.get("repo"), r.get("start")) in beside
                ):
                    continue
                s = item_seconds(r.get("steps") or [], t["new"])
                if s:
                    got.append(
                        {"start": r["start"], "repo": r.get("repo"), "s": s[0], "cpu_s": s[1]}
                        | gate_cost(r)
                    )
                if len(got) == self.alone_n:
                    break
            secs = [x["s"] for x in got]
            self.alone[c] = {
                "runs": got,
                "median": round(statistics.median(secs), 1) if secs else None,
                "min": round(min(secs), 1) if secs else None,
                "max": round(max(secs), 1) if secs else None,
            }

    def row(self, c: str, leftovers: dict[str, list[str]]) -> tuple[str, dict]:
        tries = [r for r in self.levers if r["case"] == c]
        a = self.alone[c]
        if not tries:
            return (
                f"| {self.toml[c].get('e2e_family', '(none)')} | {c} | not run | | | | | | not proved: not run |",
                {},
            )
        last = tries[-1]
        beside = [
            g
            for g in self.gates
            if g["start"] < last["end"] and g.get("end", now()) > last["start"]
        ]
        cells, why = [], []
        for g in beside:
            rec = g.get("record")
            s = item_seconds(rec.get("steps") or [], self.toml[c]["new"]) if rec else None
            g_s = f"{s[0]:.1f} s, cpu {s[1]:.1f} s" if s else "item not in record"
            cells.append(f"{g['n']} (exit {g.get('exit')}, {g_s})")
            if g.get("exit") != 0:
                why.append(f"gate {g['n']} exit {g.get('exit')}")
            if not s:
                why.append(f"gate {g['n']} has no time for the item")
            elif a["max"] is not None and s[0] > a["max"]:
                why.append(f"gate {g['n']} item {s[0]:.1f} s over alone max {a['max']}")
        res = {
            0: "parity holds",
            1: "parity FAILS",
            2: "refused",
            3: "refused: e2e family not marked",
        }
        lever = (
            f"exit {last['exit']} ({res.get(last['exit'], 'stopped or fault')}), "
            f"{iso(last['start'])} to {iso(last['end'])}, try {last['try']} of {len(tries)}, "
            f"cpu {last.get('cpu_s')} s"
        )
        ov = last["overlap_ticks"]
        overlap = f"{ov[0]} to {ov[-1]}, {len(ov)} ticks" if ov else "none"
        left = "; ".join(f"{k}: {', '.join(v)}" for k, v in leftovers.items() if v and k != KEPT)
        left = left or "none"
        if last["exit"] != 0:
            why.append(f"lever exit {last['exit']}")
        if not beside:
            why.append("no gate beside")
        if not ov:
            why.append("no overlap seen")
        if a["median"] is None:
            why.append("no alone time")
        if left != "none":
            why.append("leftovers")
        if "peak_mib" not in last:
            why.append("no peak memory")
        verdict = "**pass**" if not why else "not proved: " + "; ".join(why)
        alone = f"{a['median']}; {a['min']} to {a['max']} (n {len(a['runs'])})"
        fam = self.toml[c].get("e2e_family", "(unmarked)")
        line = (
            f"| {fam} | {c} | {lever} | {len(beside)}: {'; '.join(cells) or '-'} | {alone} | "
            f"{overlap} | {last.get('peak_mib')} MiB | {left} | {verdict} |"
        )
        return line, {"beside_gates": [g["n"] for g in beside], "verdict": verdict}

    def stop_children(self) -> None:
        for p in self.children:
            if p.poll() is None:
                try:
                    os.killpg(p.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
        for p in self.children:
            try:
                p.wait(timeout=120)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)

    def main(self) -> int:
        start = now()
        say(f"beside: out {self.out}; cases {' '.join(self.cases)}; probes {' '.join(self.probes)}")
        slot = hold_slot()
        before = snapshot(self.common, self.probes, self.cases)
        threads = [
            threading.Thread(target=f, daemon=True)
            for f in (self.gate_loop, self.lever_loop, self.sampler)
        ]
        try:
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
        after = snapshot(self.common, self.probes, self.cases)
        leftovers = {k: [x for x in after[k] if x not in before[k]] for k in after}
        self.times(start)
        head = git("rev-parse", "HEAD")
        dirty = git("status", "--porcelain")
        lines, verdicts = [], {}
        for c in self.cases:
            line, v = self.row(c, leftovers)
            lines.append(line)
            verdicts[c] = v
        header = (
            "| family | case run | lever result | gates beside (n: each n, exit, item s) | "
            "item alone: median; noise min to max | overlap seen | peak memory | leftovers | verdict |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"
        )
        mem = [t["mem_avail_mib"] for t in self.ticks if t["mem_avail_mib"]]
        notes = (
            f"Run {iso(start)} to {iso(now())}, head {head}"
            f"{' plus uncommitted: ' + '; '.join(dirty.splitlines()) if dirty else ''}. "
            f"Gates: {len(self.gates)}, exits {[g.get('exit') for g in self.gates]}. "
            f"Lowest MemAvailable seen: {min(mem) if mem else '?'} MiB."
        )
        mine = [gate_cost(g["record"]) for g in self.gates if g.get("record")]
        beside = ", ".join(f"{x['gate_s']:.0f}, {x['gate_cpu_s']:.0f}" for x in mine) or "none"
        for c in self.cases:
            runs = self.alone[c]["runs"]
            notes += (
                f"\nGate wall s, CPU s (items summed): beside {beside}; {c}'s alone gates: wall "
                f"{spread([x['gate_s'] for x in runs])}, CPU {spread([x['gate_cpu_s'] for x in runs])}."
            )
        (self.out / "table.md").write_text(f"{notes}\n\n{header}\n" + "\n".join(lines) + "\n")
        (self.out / "run.json").write_text(
            json.dumps(
                {
                    "start": iso(start),
                    "head": head,
                    "dirty": dirty,
                    "cases": self.cases,
                    "probes": self.probes,
                    "gates": self.gates,
                    "levers": self.levers,
                    "alone": self.alone,
                    "before": before,
                    "after": after,
                    "leftovers": leftovers,
                    "verdicts": verdicts,
                },
                indent=1,
                default=str,
            )
            + "\n"
        )
        print(notes)
        print(header)
        print("\n".join(lines))
        return 0 if all(v.get("verdict") == "**pass**" for v in verdicts.values()) else 1


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("case", nargs="+")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--max-gates", type=int, default=12)
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--alone", type=int, default=12)
    ap.add_argument("--probe", action="append")
    args = ap.parse_args()

    def on_signal(signum: int, _frame: object) -> None:
        stopping.set()
        say(f"beside: {signal.Signals(signum).name}: stopping the gate and the lever")

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)
    return Run(args).main()


if __name__ == "__main__":
    sys.exit(main())
