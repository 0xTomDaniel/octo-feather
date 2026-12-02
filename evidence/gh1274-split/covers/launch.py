#!/usr/bin/env python3
"""launch.py: what one launch of scripts/octo-feather-lane costs on several trees, and how often the lane's
heaviest tests launch it (#1334, director's additions). Python stdlib only, plus the real strace.

  launch.py launches NAME=TREE... [--n N] [--only NAME]
      N rounds (default 20); each round runs every command once on each tree, the tree order rotating by round so
      box load falls on all alike, and `python3 -c pass` once as the interpreter floor. Each launch: CPU (ru_utime
      + ru_stime of the child, os.wait4) and wall (perf_counter around fork to reap). Isolation: an empty cwd, a
      scratch HOME and XDG_STATE_HOME, PATH = a dir whose gh and herdr refuse offline, then /usr/bin:/bin (the
      script's `#!/usr/bin/env python3` finds the system python3, the same for every tree). Prints a markdown
      table, median and p90 per command and tree, and the load averages. p90: the true nearest rank, the
      ceil(0.9 n)-th smallest.
  launch.py counts --tree NAME=TREE... ID...
      Per tree and per test file among IDS: one `just test` of that file's ids under `strace -f -c -U calls -P
      <tree>/scripts/octo-feather-lane -e trace=execve --status=successful`: strace itself counts the successful
      execves of that one path, once per invocation (the python3 its shebang then runs is another path).
  launch.py cpu --tree NAME=TREE... --runs R ID...
      R runs per tree of `just test --junitxml ... ID...`, trees rotating by run; each test file's CPU the sum of
      its items' cpu_s (the gate's own per-item CPU, tests/gate/conftest.py), read from the report through
      junit_cases(), which refuses a report missing a consumed field or holding a failed or skipped item; and the
      whole run's CPU (os.wait4 on just, children included) and wall.
"""

from __future__ import annotations

import argparse
import math
import os
import statistics
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

REPORT = "Verdict: clear\nRange: aaaaaaaa..bbbbbbbb\nChecks: none\nOwners: none\n"
# (name, arguments, stdin)
COMMANDS: list[tuple[str, list[str], str]] = [
    ("--help", ["--help"], ""),
    ("no argument", [], ""),
    ("fields - (review: a 4-line report on stdin)", ["fields", "-"], REPORT),
    ("verdict x (review: usage refusal)", ["verdict", "x"], ""),
    ("tickets 1 (no spec dir: refused after parsing)", ["tickets", "1"], ""),
    ("report (offline: scratch state, gh refusing)", ["report"], ""),
    ("reflect x (no such open lane: refused)", ["reflect", "x"], ""),
    ("seam 1 (usage refusal)", ["seam", "1"], ""),
    ("merge-ask abc (refusal; loads merge_ask.py on every tree)", ["merge-ask", "abc"], ""),
]
FLOOR = "python3 -c pass (floor)"


def q(xs: list[float], p: float) -> float:
    """The true nearest-rank P quantile: the ceil(P n)-th smallest of XS."""
    xs = sorted(xs)
    return xs[max(1, math.ceil(p * len(xs))) - 1]


def trees_of(specs: list[str]) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for s in specs:
        name, sep, path = s.partition("=")
        if not sep or not name or not Path(path, "scripts/octo-feather-lane").is_file():
            sys.exit(f"launch: tree {s!r}: want NAME=TREE, TREE holding scripts/octo-feather-lane")
        out[name] = Path(path).resolve()
    return out


def head(tree: Path) -> str:
    return subprocess.run(["git", "-C", str(tree), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                          text=True, check=True).stdout.strip()


def scratch() -> tuple[dict[str, str], Path]:
    d = Path(tempfile.mkdtemp(prefix="launch-"))
    (d / "bin").mkdir()
    for tool in ("gh", "herdr"):
        f = d / "bin" / tool
        f.write_text('#!/bin/sh\necho "offline (launch harness)" >&2; exit 1\n')
        f.chmod(0o755)
    for sub in ("home", "state", "cwd"):
        (d / sub).mkdir()
    env = {"HOME": str(d / "home"), "XDG_STATE_HOME": str(d / "state"), "PATH": f"{d / 'bin'}:/usr/bin:/bin",
           "LANG": "C.UTF-8"}
    return env, d / "cwd"


def once(argv: list[str], env: dict[str, str], cwd: Path, stdin: str) -> tuple[float, float, int]:
    """(CPU seconds of the child, wall seconds, exit status) of one launch, STDIN fed to it."""
    with tempfile.TemporaryFile() as inp:
        inp.write(stdin.encode())
        inp.seek(0)
        t = time.perf_counter()
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdin=inp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _pid, status, ru = os.wait4(p.pid, 0)
        wall = time.perf_counter() - t
    p.returncode = os.waitstatus_to_exitcode(status)
    return ru.ru_utime + ru.ru_stime, wall, p.returncode


def rotate(names: list[str], r: int) -> list[str]:
    k = r % len(names)
    return names[k:] + names[:k]


def launches(trees: dict[str, Path], n: int, only: str | None) -> None:
    env, cwd = scratch()
    names = list(trees)
    cmds = [c for c in COMMANDS if only is None or c[0] == only]
    cpu: dict[tuple[str, str], list[float]] = {}
    wall: dict[tuple[str, str], list[float]] = {}
    codes: dict[tuple[str, str], set[int]] = {}

    def keep(key: tuple[str, str], got: tuple[float, float, int]) -> None:
        cpu.setdefault(key, []).append(got[0])
        wall.setdefault(key, []).append(got[1])
        codes.setdefault(key, set()).add(got[2])

    loads = [os.getloadavg()[0]]
    for r in range(n):
        for name, args, stdin in cmds:
            for tree in rotate(names, r):
                keep((name, tree), once([str(trees[tree] / "scripts/octo-feather-lane"), *args], env, cwd, stdin))
        keep((FLOOR, "-"), once(["python3", "-c", "pass"], env, cwd, ""))
        loads.append(os.getloadavg()[0])
    py = subprocess.run(["python3", "--version"], env=env, capture_output=True, text=True, check=False).stdout.strip()
    print("Trees: " + ", ".join(f"{k} {head(v)} ({v})" for k, v in trees.items()) + f". {n} launches per command "
          f"and tree, interleaved (tree order rotating by round). Interpreter: {py} (/usr/bin/env).")
    print(f"Box load average (1 min) over the run: start {loads[0]:.1f}, median {statistics.median(loads):.1f}, "
          f"max {max(loads):.1f}, end {loads[-1]:.1f}.\n")
    print("| command | tree | exit | CPU median ms | CPU p90 ms | wall median ms | wall p90 ms |")
    print("|---|---|---|---|---|---|---|")
    for name, _a, _s in [*cmds, (FLOOR, [], "")]:
        for tree in (["-"] if name == FLOOR else names):
            cs, ws = cpu[(name, tree)], wall[(name, tree)]
            print(f"| {name} | {tree} | {','.join(map(str, sorted(codes[(name, tree)])))} | "
                  f"{1000 * statistics.median(cs):.0f} | {1000 * q(cs, .9):.0f} | "
                  f"{1000 * statistics.median(ws):.0f} | {1000 * q(ws, .9):.0f} |")


def by_file(ids: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for i in ids:
        out.setdefault(i.split("::")[0] if "test_script[" not in i else i, []).append(i)
    return out


def strace_calls(summary: str, what: str) -> int:
    """The execve count of strace's `-c -U calls` summary: the one row naming `total`, its integer calls column
    (no successful execve: strace prints no rows, 0)."""
    rows = [ln.split() for ln in summary.splitlines() if ln.strip() and not ln.startswith("-")]
    if not rows:
        return 0
    if rows[0] != ["calls", "syscall"]:
        sys.exit(f"launch: {what}: strace summary header is {rows[0]}, want ['calls', 'syscall']")
    total = [r for r in rows[1:] if len(r) == 2 and r[1] == "total"]
    if len(total) != 1 or not total[0][0].isdigit():
        sys.exit(f"launch: {what}: strace summary has no single integer total row: {rows[1:]}")
    return int(total[0][0])


def counts(trees: dict[str, Path], ids: list[str]) -> None:
    files = by_file(ids)
    print("| test | " + " | ".join(f"{k} launches (just test exit)" for k in trees) + " |")
    print("|---|" + "---|" * len(trees))
    for f, fids in files.items():
        cells: list[str] = []
        for tree, root in trees.items():
            with tempfile.TemporaryDirectory(prefix="launch-strace-") as d:
                out = Path(d, "summary")
                p = subprocess.run(["strace", "-f", "-qq", "-c", "-U", "calls", "-P",
                                    str(root / "scripts/octo-feather-lane"), "-e", "trace=execve",
                                    "--status=successful", "-o", str(out), "just", "test", *fids], cwd=root,
                                   capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
                n = strace_calls(out.read_text() if out.is_file() else "", f"{tree} {f}")
                cells.append(f"{n} ({p.returncode})")
                sys.stderr.write(f"launch: counts {tree} {f}: {n}, exit {p.returncode}\n")
        print(f"| {f} | " + " | ".join(cells) + " |")


@dataclass(frozen=True)
class Case:
    """One pytest item of a junit report: its test file and its CPU seconds (the gate's cpu_s property)."""

    file: str
    cpu_s: float


def junit_cases(xml: Path) -> list[Case]:
    """The items of our pytest's junit XML report, validated: every testcase has a classname and name, passed (no
    failure, error or skipped child) and one numeric, non-negative cpu_s property; else exit naming the item and
    the field. A tests/*.sh item's file is its script."""
    if not xml.is_file():
        sys.exit(f"launch: no junit report at {xml}: the run measured nothing")
    out: list[Case] = []
    for case in ET.parse(xml).iter("testcase"):  # noqa: S314  # our own pytest's report
        cls, name = case.get("classname"), case.get("name")
        if not cls or not name:
            sys.exit(f"launch: {xml}: a testcase without classname or name: {case.attrib}")
        item = f"{cls}::{name}"
        bad = [c.tag for c in case if c.tag in ("failure", "error", "skipped")]
        if bad:
            sys.exit(f"launch: {xml}: {item}: {bad[0]}: an incomplete measurement")
        vals = [p.get("value") for p in case.iter("property") if p.get("name") == "cpu_s"]
        if len(vals) != 1:
            sys.exit(f"launch: {xml}: {item}: field cpu_s: {len(vals)} values, want 1")
        try:
            cpu = float(vals[0] or "")
        except ValueError:
            sys.exit(f"launch: {xml}: {item}: field cpu_s: {vals[0]!r} is not a number")
        if cpu < 0 or math.isnan(cpu):
            sys.exit(f"launch: {xml}: {item}: field cpu_s: {cpu} is negative or NaN")
        f = ("tests/" + name.removeprefix("test_script[tests/").removesuffix("]")) if name.startswith(
            "test_script[") else cls.replace(".", "/") + ".py"
        out.append(Case(f, cpu))
    if not out:
        sys.exit(f"launch: {xml}: no testcase: the run measured nothing")
    return out


def cpu(trees: dict[str, Path], runs: int, ids: list[str]) -> None:
    names = list(trees)
    rows: dict[str, dict[str, list[float]]] = {}
    totals: dict[str, list[tuple[float, float]]] = {k: [] for k in names}
    print(f"Box load average (1 min) before the timed runs: {os.getloadavg()[0]:.1f}")
    for r in range(runs):
        for tree in rotate(names, r):
            with tempfile.TemporaryDirectory(prefix="launch-junit-") as d:
                xml = Path(d, "j.xml")
                t = time.perf_counter()
                p = subprocess.Popen(["just", "test", f"--junitxml={xml}", *ids], cwd=trees[tree],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                _pid, status, ru = os.wait4(p.pid, 0)
                totals[tree].append((ru.ru_utime + ru.ru_stime, time.perf_counter() - t))
                rc = os.waitstatus_to_exitcode(status)
                sys.stderr.write(f"launch: cpu {tree} run {r + 1}: exit {rc}\n")
                if rc:
                    sys.exit(f"launch: {tree} run {r + 1}: just test exited {rc}: an incomplete measurement")
                per: dict[str, float] = {}
                for c in junit_cases(xml):
                    per[c.file] = per.get(c.file, 0.0) + c.cpu_s
                for f, v in per.items():
                    rows.setdefault(f, {}).setdefault(tree, []).append(v)
    print("\n| test file | " + " | ".join(f"{k} CPU s (runs), mean" for k in names) + " |")
    print("|---|" + "---|" * len(names))
    for f in sorted(rows):
        cells = [" ".join(f"{x:.1f}" for x in rows[f].get(k, [])) + f", {statistics.mean(rows[f][k]):.1f}"
                 if rows[f].get(k) else "-" for k in names]
        print(f"| {f} | " + " | ".join(cells) + " |")
    print(f"\nBox load average (1 min) after the timed runs: {os.getloadavg()[0]:.1f}")
    for tree, xs in totals.items():
        print(f"\n{tree}: whole `just test` run CPU s {' '.join(f'{c:.1f}' for c, _w in xs)}; wall s "
              f"{' '.join(f'{w:.0f}' for _c, w in xs)} (wall includes waiting for a fast-run turn)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("launches")
    s.add_argument("trees", nargs="+")
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--only")
    s = sub.add_parser("counts")
    s.add_argument("--tree", action="append", required=True)
    s.add_argument("ids", nargs="+")
    s = sub.add_parser("cpu")
    s.add_argument("--tree", action="append", required=True)
    s.add_argument("--runs", type=int, default=3)
    s.add_argument("ids", nargs="+")
    a = ap.parse_args()
    if a.cmd == "launches":
        launches(trees_of(a.trees), a.n, a.only)
    elif a.cmd == "counts":
        counts(trees_of(a.tree), a.ids)
    else:
        cpu(trees_of(a.tree), a.runs, a.ids)


if __name__ == "__main__":
    main()
