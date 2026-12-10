#!/usr/bin/env python3
"""Agent role memory sampler (#1611): read only, never signals or writes to any process or cgroup.

  evidence/gh1611-role-memory/sample.py OUT [EVERY]

Every EVERY seconds (default 20) until killed, appends one JSON line per live factory agent to
OUT: each Pi process found by its OCTO_FEATHER_ROLE environment (any user process whose argv[0]
ends in /pi) with a pane (HERDR_PANE_ID) and no Pi among its ancestors, with its pane, cwd, start, agent scope (its cgroup) and:

- pi_hwm, shell_hwm: VmHWM (bytes) of the Pi process and of its parent shell (the pane's own
  memory: a process's resident high-water mark, its own pages only, no child's);
- own_hwm: the sum of VmHWM over the scope's non-run members: every process in the agent scope's
  cgroup.procs except the run members, a run member being a process with an ancestor (itself
  included) in the scope whose argv names a run (RUN below: a gate, a qc, a just recipe, a
  scratch run), or one whose TMPDIR is in the factory dir (/tmp/of-UID) but outside the Pi's own
  TMPDIR root (a run's root, live or removed: what a gate left running, reparented, holds it); a Pi started by the agent's own
  tools (a reflector under lane archive) is a member, not an agent of its own;
- scope_peak: the agent scope's cgroup v2 memory.peak (bytes; includes page cache and what ran in
  the scope, runs too where they ran there);
- runs_scoped: whether the agent's worktree's octo-feather-scratch makes run scopes (#1597:
  `class RunScope` in its source), so its runs left the agent scope and scope_peak excludes them.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

RUN = re.compile(r"(^|/)(just|octo-feather-gate|octo-feather-qc|octo-feather-integrate)( |$)|octo-feather-scratch run ")
KB = 1024
BOOT = next(
    int(ln.split()[1]) for ln in Path("/proc/stat").read_text().splitlines() if ln.startswith("btime ")
)


def status(pid: str) -> dict[str, str]:
    try:
        lines = Path(f"/proc/{pid}/status").read_text().splitlines()
    except OSError:
        return {}
    return {k: v.strip() for k, _, v in (ln.partition(":") for ln in lines)}


def hwm(pid: str) -> int:
    v = status(pid).get("VmHWM", "0 kB").split()[0]
    return int(v) * KB if v.isdigit() else 0


def argv(pid: str) -> str:
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
    except OSError:
        return ""


def environ(pid: str) -> dict[str, str]:
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    except OSError:
        return {}
    return dict(kv.decode(errors="replace").split("=", 1) for kv in raw if b"=" in kv)


def cgroup(pid: str) -> str:
    try:
        lines = Path(f"/proc/{pid}/cgroup").read_text().splitlines()
    except OSError:
        return ""
    return next((x[3:] for x in lines if x.startswith("0::")), "")


def own(cg: str, mine: str) -> int:
    """Sum of VmHWM over the scope's non-run members; MINE the Pi's own TMPDIR."""
    try:
        procs = Path(f"/sys/fs/cgroup{cg}/cgroup.procs").read_text().split()
    except OSError:
        return 0
    members = set(procs)
    parent = {p: status(p).get("PPid", "") for p in procs}
    run: set[str] = set()
    for p in procs:
        q, seen = p, set()
        while q in members and q not in seen:
            seen.add(q)
            if RUN.search(argv(q)):
                run.add(p)
                break
            q = parent.get(q, "")
    run |= {p for p in procs if in_run_root(environ(p).get("TMPDIR", ""), mine)}
    return sum(hwm(p) for p in procs if p not in run)


def in_run_root(tmp: str, mine: str) -> bool:
    """TMP is in the factory dir (octo-feather-scratch, Files) and outside root MINE."""
    factory = f"/tmp/of-{os.getuid()}/"
    if not tmp.startswith(factory):
        return False
    root = factory + tmp[len(factory) :].split("/", 1)[0]
    return not (mine == root or mine.startswith(root + "/"))


def nested(pid: str) -> bool:
    """PID has a Pi process among its ancestors: started by an agent's tool, not a pane's agent."""
    q = status(pid).get("PPid", "")
    while q and q not in ("0", "1"):
        if argv(q).split(" ", 1)[0].endswith("/pi"):
            return True
        q = status(q).get("PPid", "")
    return False


def scoped(cwd: str) -> bool:
    try:
        return "class RunScope" in (Path(cwd) / "scripts" / "octo-feather-scratch").read_text()
    except OSError:
        return False


def sample() -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        a = argv(d.name)
        if not a.split(" ", 1)[0].endswith("/pi") or nested(d.name):
            continue
        env = environ(d.name)
        role = env.get("OCTO_FEATHER_ROLE")
        if not role or not env.get("HERDR_PANE_ID"):  # a pane's agent has its pane
            continue
        cg = cgroup(d.name)
        try:
            cwd = str((d / "cwd").readlink())
            ticks = int((d / "stat").read_text().rsplit(")", 1)[1].split()[19])
            start = BOOT + ticks / os.sysconf("SC_CLK_TCK")
            peak = int(Path(f"/sys/fs/cgroup{cg}/memory.peak").read_text())
        except (OSError, ValueError):
            continue
        ppid = status(d.name).get("PPid", "")
        out.append(
            {
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "pid": int(d.name),
                "role": role,
                "pane": env.get("HERDR_PANE_ID", ""),
                "cwd": cwd,
                "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
                "scope": cg.rsplit("/", 1)[-1],
                "pi_hwm": hwm(d.name),
                "shell_hwm": hwm(ppid) if ppid else 0,
                "own_hwm": own(cg, env.get("TMPDIR", "")),
                "v": 2,
                "scope_peak": peak,
                "runs_scoped": scoped(cwd),
            }
        )
    return out


def main() -> None:
    out = Path(sys.argv[1])
    every = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    while True:
        with out.open("a") as f:
            for line in sample():
                f.write(json.dumps(line) + "\n")
        time.sleep(every)


if __name__ == "__main__":
    main()
