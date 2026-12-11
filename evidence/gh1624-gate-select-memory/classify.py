"""Each kit gate run on this box with a memory peak, sorted into the run kinds of #1624 (the rule:
`octo-feather-gate --help`, kind), printed by kind, largest first. Read only.

Usage: python3 classify.py STATE_DIR (the octo-feather state dir: `octo-feather-state`).

A run's line in scratch-peaks.jsonl (kind gate, memory_peak set) is joined to its trend line in
check-runs.jsonl (tests/gate/conftest.py): same repo as the run's cwd, the trend's start from 5 s
before the run's start to 300 s after it and not after the run's end, the nearest. Its kind:
gate when the trend's tier is full; gate-fast when its steps hold a static recipe item
(tests/gate/test_gate.py::test_recipe[...]), as the fast tier's do; else gate-select. A run with
no trend line (refused, or stopped before pytest) is listed apart, unsorted. The kind is read off
what the trend line recorded, as close to the rule as a past run's record allows.
"""

import datetime as dt
import json
import sys
from pathlib import Path


def t(s: str) -> float:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


state = Path(sys.argv[1])
peaks = []
for i, ln in enumerate((state / "scratch-peaks.jsonl").open(), 1):
    try:
        d = json.loads(ln)
    except ValueError:
        continue
    if d.get("kind") == "gate" and isinstance(d.get("memory_peak"), int):
        peaks.append((i, d))
runs = []
for ln in (state / "check-runs.jsonl").open():
    try:
        d = json.loads(ln)
    except ValueError:
        continue
    if d.get("start", "") < "2026-12-06":
        continue
    nodes = [s.get("node", "") for s in d.get("steps", [])]
    runs.append((t(d["start"]), d["repo"], d.get("tier"), nodes, d["start"]))
kinds: dict[str, list] = {"gate": [], "gate-fast": [], "gate-select": [], "no trend line": []}
for i, p in peaks:
    s = t(p["start"])
    m = [r for r in runs if r[1] == p["cwd"] and -5 <= r[0] - s <= 300 and r[0] <= p["end"]]
    if not m:
        kinds["no trend line"].append((i, p, None, 0))
        continue
    r = min(m, key=lambda r: abs(r[0] - s))
    rec = sum("::test_recipe[" in n for n in r[3])
    k = "gate" if r[2] == "full" else ("gate-fast" if rec else "gate-select")
    kinds[k].append((i, p, r, rec))
for k, v in kinds.items():
    print(f"## {k}: {len(v)} runs")
    for i, p, r, rec in sorted(v, key=lambda x: -x[1]["memory_peak"]):
        extra = (
            f"items {len(r[3])}, recipe items {rec}, trend start {r[4]}, tier {r[2]}"
            if r
            else "no trend line"
        )
        mp = p["memory_peak"]
        print(
            f"line {i}: {mp} B ({mp / 2**20:.0f} MiB), start {p['start']},"
            f" {p['cwd'].split('/')[-1]}, exit {p['exit']}; {extra}"
        )
