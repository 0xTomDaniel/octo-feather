#!/usr/bin/env python3
"""mount-holders.py: what holds a mount, for tests/lib/user-mise.sh's clean-up (#1385; owner ruling
2026-11-28 #1343: a failed teardown names its cause in the gate's output).

A test helper run as a command, in the fixture's mount namespace, when an unmount there failed; in
tests/lib/ so the gate's tests/*.sh glob does not collect it. Reads /proc only (no fuser: CI's
image may lack it); stdlib only, as the kit's scripts.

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


def under(p: str, roots: list[str]) -> bool:
    return any(p == r or p.startswith(r.rstrip("/") + "/") for r in roots)


def mounts(roots: list[str]) -> set[int]:
    """Ids of this namespace's mounts at or under ROOTS (mountinfo: id first, mount point fifth)."""
    ids: set[int] = set()
    with open("/proc/self/mountinfo") as f:
        for line in f:
            fields = line.split()
            point = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), fields[4])
            if under(point, roots):
                ids.add(int(fields[0]))
    return ids


def mount_of(link: str) -> int | None:
    """The id of the mount LINK (/proc/PID/cwd, root or fd/N) points into, or None unreadable."""
    try:
        fd = os.open(link, os.O_PATH)
    except OSError:
        return None
    try:
        with open(f"/proc/self/fdinfo/{fd}") as f:
            return next((int(ln.split()[1]) for ln in f if ln.startswith("mnt_id:")), None)
    finally:
        os.close(fd)


def ancestors() -> set[int]:
    pids, pid = set(), os.getpid()
    while pid > 0:
        pids.add(pid)
        try:
            with open(f"/proc/{pid}/stat") as f:
                stat = f.read()
        except OSError:
            break
        pid = int(stat[stat.rindex(")") + 2 :].split()[1])
    return pids


def holds(pid: str, ids: set[int], roots: list[str], here: str) -> list[str]:
    what: list[str] = []
    try:
        lives = os.readlink(f"/proc/{pid}/ns/mnt") == here
    except OSError:
        lives = False
    if lives:
        what.append("lives in the fixture's mount namespace")
    links = [("cwd", f"/proc/{pid}/cwd"), ("root", f"/proc/{pid}/root")]
    try:
        fds = sorted(os.listdir(f"/proc/{pid}/fd"), key=int)
    except OSError:
        fds = []
    links += [(f"fd {n}", f"/proc/{pid}/fd/{n}") for n in fds]
    for name, link in links:
        if mount_of(link) in ids:
            try:
                what.append(f"{name} {os.readlink(link)}")
            except OSError:
                continue
    if lives:
        try:
            with open(f"/proc/{pid}/maps") as f:
                maps = {ln.split(None, 5)[5].strip() for ln in f if len(ln.split(None, 5)) == 6}
        except OSError:
            maps = set()
        what += [f"map {m}" for m in sorted(maps) if under(m, roots)]
    return what


def command(pid: str) -> str:
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            argv = f.read().rstrip(b"\0").split(b"\0")
        line = " ".join(a.decode(errors="replace") for a in argv)
        if line:
            return line
        with open(f"/proc/{pid}/comm") as f:
            return f"[{f.read().strip()}]"
    except OSError:
        return "?"


def main() -> int:
    roots = [os.path.realpath(p) for p in sys.argv[1:]]
    if not roots:
        print(__doc__, file=sys.stderr)
        return 2
    ids, mine, here = mounts(roots), ancestors(), os.readlink("/proc/self/ns/mnt")
    found = 0
    for pid in sorted((p for p in os.listdir("/proc") if p.isdigit()), key=int):
        if int(pid) in mine:
            continue
        what = holds(pid, ids, roots, here)
        if what:
            found += 1
            print(f"holder pid {pid} ({command(pid)}): {'; '.join(what)}")
    if not found:
        print("no holder found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
