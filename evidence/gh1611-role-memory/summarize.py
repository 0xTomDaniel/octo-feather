#!/usr/bin/env python3
"""Summary of the #1611 role memory measurement, as Markdown tables.

  evidence/gh1611-role-memory/summarize.py SAMPLES PEAKS

SAMPLES: sample.py's output. PEAKS: the box's scratch-peaks.jsonl (octo-feather-scratch --help,
Space). Prints: one row per agent sampled (its last sample: VmHWM only grows; own_hwm, the sum
over the scope's non-run members, as its largest over the samples taken with sample.py's final
run-member rule, field v 2; the first 4 minutes' samples, before it, counted a gate's reparented
leftovers as the agent's own, so their own_hwm is shown apart, as own v1), the count and largest per
role and per class, the agents' lines recorded at close (#1605), and per run kind the lines with
a memory peak, the largest with its line number.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

MIB = 1 << 20
CLASS = {"supervisor": "supervisor", "director": "director", "shaper": "shaper"}  # else worker


def mib(n: int) -> str:
    return f"{n / MIB:,.0f} MiB"


def main() -> None:
    samples, peaks = Path(sys.argv[1]), Path(sys.argv[2])
    agents: dict[int, dict[str, object]] = {}
    for ln in samples.read_text().splitlines():
        d = json.loads(ln)
        a = agents.setdefault(d["pid"], d | {"first": d["at"], "own_max": 0, "n": 0})
        a |= {k: d[k] for k in ("at", "pi_hwm", "shell_hwm", "scope_peak", "runs_scoped")}
        key = "own_max" if d.get("v") == 2 else "own_v1"  # the run-member rule's final form, or not
        a[key] = max(int(a.get(key, 0)), d["own_hwm"])  # pyright: ignore[reportArgumentType]
        a["n"] = int(a["n"]) + 1  # pyright: ignore[reportArgumentType]
    out = ["## Agents sampled", "", "| role | pane | work (cwd) | Pi started | first, last sample (UTC) | samples | Pi VmHWM | own (sum VmHWM, non-run members) | own v1 | scope memory.peak | runs in run scopes |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    by_role: dict[str, list[dict[str, object]]] = defaultdict(list)
    for a in sorted(agents.values(), key=lambda a: (str(a["role"]), str(a["start"]))):
        by_role[str(a["role"])].append(a)
        out.append(
            f"| {a['role']} | {a['pane']} | {str(a['cwd']).removeprefix(str(Path.home()) + '/')} | {a['start']} |"
            f" {a['first']}, {a['at']} | {a['n']} | {mib(int(a['pi_hwm']))} | {mib(int(a['own_max']))} | {mib(int(a.get('own_v1', 0)))} |"  # pyright: ignore[reportArgumentType]
            f" {mib(int(a['scope_peak']))} | {'yes' if a['runs_scoped'] else 'no'} |"  # pyright: ignore[reportArgumentType]
        )
    out += ["", "## Per role", "", "| role | class | agents | largest own (pane) | largest Pi VmHWM |", "| --- | --- | --- | --- | --- |"]
    for role, rs in sorted(by_role.items()):
        top = max(rs, key=lambda a: int(a["own_max"]))  # pyright: ignore[reportArgumentType]
        pi = max(int(a["pi_hwm"]) for a in rs)  # pyright: ignore[reportArgumentType]
        out.append(f"| {role} | {CLASS.get(role, 'worker')} | {len(rs)} | {mib(int(top['own_max']))} ({top['pane']}) | {mib(pi)} |")  # pyright: ignore[reportArgumentType]
    out += ["", "## Agent lines recorded at close or park (#1605)", "", "| line | at | role | class | pane | memory.peak | ended |", "| --- | --- | --- | --- | --- | --- | --- |"]
    kinds: dict[str, list[tuple[int, dict[str, object]]]] = defaultdict(list)
    for i, ln in enumerate(peaks.read_text().splitlines(), 1):
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        if "role" in d:
            out.append(f"| {i} | {d['at']} | {d['role']} | {d['class']} | {d['pane']} | {d['memory_peak']} B ({mib(d['memory_peak'])}) | {d['ended']} |")
        elif isinstance(d.get("memory_peak"), int):
            kinds[d["kind"]].append((i, d))
    out += ["", "## Run kinds' recorded memory peaks", "", "| kind | lines with a memory peak | largest | its line | started | cwd | exit |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for k, ls in sorted(kinds.items()):
        i, d = max(ls, key=lambda x: int(x[1]["memory_peak"]))  # pyright: ignore[reportArgumentType]
        out.append(f"| {k} | {len(ls)} | {d['memory_peak']} B ({mib(int(d['memory_peak']))}) | {i} | {d['start']} | {str(d['cwd']).removeprefix(str(Path.home()) + '/')} | {d['exit']} |")  # pyright: ignore[reportArgumentType]
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
