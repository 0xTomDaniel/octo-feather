#!/usr/bin/env python3
"""sample.py OUT SECONDS: how fast a new agent scope grows to its peak (#1621), read only.

Every agent scope this user's manager holds (octo-feather-agent-*.scope under app.slice) that
was not there when this started is a new spawn (herdr-spawn adopts the pane's shell, then starts
Pi). From the moment it is first seen, its memory.current and memory.peak are read every second
for SECONDS in all, one JSON line each to OUT: unit, t (seconds since first seen), current, peak
(bytes). Nothing is written to any cgroup, no process is signalled. summarize.py reads OUT."""

import json
import os
import sys
import time
from pathlib import Path

uid = os.getuid()
APP = Path(f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service/app.slice")


def agents() -> set[str]:
    return {d.name for d in APP.iterdir() if d.name.startswith("octo-feather-agent-")}


def main() -> None:
    out, total = Path(sys.argv[1]), float(sys.argv[2])
    old, seen = agents(), {}
    end = time.monotonic() + total
    with out.open("a") as f:
        while time.monotonic() < end:
            now = time.monotonic()
            for u in agents() - old:
                seen.setdefault(u, now)
                try:
                    cur = int((APP / u / "memory.current").read_text())
                    peak = int((APP / u / "memory.peak").read_text())
                except (OSError, ValueError):
                    continue
                line = {"unit": u, "t": round(now - seen[u], 1), "current": cur, "peak": peak}
                f.write(json.dumps(line) + "\n")
            f.flush()
            time.sleep(1)


if __name__ == "__main__":
    main()
