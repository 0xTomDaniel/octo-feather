#!/usr/bin/env python3
"""mount-holders.py: what holds a mount, for tests/lib/user-mise.sh's clean-up (#1385; owner ruling
2026-11-28 #1343: a failed teardown names its cause in the gate's output).

A test helper run as a command, in the fixture's mount namespace, when an unmount there failed; in
tests/lib/ so the gate's tests/*.sh glob does not collect it. Reads /proc only: fuser -m matches a
filesystem, not a mount (the fixture HOME shares /tmp's), and CI's image may lack it; stdlib only,
as the kit's scripts.

  mount-holders.py PATH...
      One line per process (this one and its ancestors aside) that holds a mount of this namespace
      at or under a PATH, or lives in this mount namespace:
        holder pid PID (COMMAND LINE): WHAT; WHAT...
      WHAT: `lives in the fixture's mount namespace`; `cwd P`, `root P`, `fd N P` (P on one of
      those mounts: the mount id the kernel gives for it, so a process of another namespace counts
      only when it holds this namespace's mount); `map P` (a mapped file under a PATH, read for
      processes living here). `no holder found` when none. A process /proc does not let this one
      read is passed over. Exit 0; 2 on usage.
"""

import os
import re
import sys
from pathlib import Path

PROC = Path("/proc")


def under(p: str, roots: list[str]) -> bool:
    return any(p == r or p.startswith(r.rstrip("/") + "/") for r in roots)


def mounts(roots: list[str]) -> set[int]:
    """Ids of this namespace's mounts at or under ROOTS (mountinfo: id first, mount point fifth)."""
    ids: set[int] = set()
    for line in (PROC / "self" / "mountinfo").read_text().splitlines():
        fields = line.split()
        point = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), fields[4])
        if under(point, roots):
            ids.add(int(fields[0]))
    return ids


def mount_of(link: Path) -> int | None:
    """The id of the mount LINK (/proc/PID/cwd, root or fd/N) points into, or None unreadable."""
    try:
        fd = os.open(link, os.O_PATH)
    except OSError:
        return None
    try:
        info = (PROC / "self" / "fdinfo" / str(fd)).read_text().splitlines()
        return next((int(ln.split()[1]) for ln in info if ln.startswith("mnt_id:")), None)
    finally:
        os.close(fd)


def ancestors() -> set[int]:
    pids: set[int] = set()
    pid = os.getpid()
    while pid > 0:
        pids.add(pid)
        try:
            stat = (PROC / str(pid) / "stat").read_text()
        except OSError:
            break
        pid = int(stat[stat.rindex(")") + 2 :].split()[1])
    return pids


def readlink(link: Path) -> str | None:
    try:
        return str(link.readlink())
    except OSError:
        return None


def holds(pid: Path, ids: set[int], roots: list[str], here: str | None) -> list[str]:
    lives = readlink(pid / "ns" / "mnt") == here
    what = ["lives in the fixture's mount namespace"] if lives else []
    try:
        fds = sorted((f.name for f in (pid / "fd").iterdir()), key=int)
    except OSError:
        fds = []
    links = [("cwd", pid / "cwd"), ("root", pid / "root")]
    links += [(f"fd {n}", pid / "fd" / n) for n in fds]
    for name, link in links:
        if mount_of(link) in ids and (target := readlink(link)) is not None:
            what.append(f"{name} {target}")
    if lives:
        try:
            rows = [ln.split(None, 5) for ln in (pid / "maps").read_text().splitlines()]
        except OSError:
            rows = []
        maps = {r[5].strip() for r in rows if len(r) == 6}
        what += [f"map {m}" for m in sorted(maps) if under(m, roots)]
    return what


def command(pid: Path) -> str:
    try:
        argv = (pid / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
        line = " ".join(a.decode(errors="replace") for a in argv)
        return line or f"[{(pid / 'comm').read_text().strip()}]"
    except OSError:
        return "?"


def main() -> int:
    roots = [os.path.realpath(p) for p in sys.argv[1:]]
    if not roots:
        sys.stderr.write(__doc__ or "")
        return 2
    ids, mine, here = mounts(roots), ancestors(), readlink(PROC / "self" / "ns" / "mnt")
    pids = sorted((p for p in PROC.iterdir() if p.name.isdigit()), key=lambda p: int(p.name))
    held = {p: holds(p, ids, roots, here) for p in pids if int(p.name) not in mine}
    lines = [f"holder pid {p.name} ({command(p)}): {'; '.join(w)}\n" for p, w in held.items() if w]
    sys.stdout.write("".join(lines) or "no holder found\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
