#!/usr/bin/env python3
"""pi_start.py OUT ROLE_FILE CWD BRIEF: one Pi's memory from its start (#1621).

Starts `pi-role ROLE_FILE -p BRIEF` in CWD inside a new transient scope of this user's manager
(octo-feather-test-<hex>.scope: no kit scope, so no admission reckons it), and reads the scope's
memory.current and memory.peak every 0.5 s from the scope's start until Pi exits, one JSON line each
to OUT: t (seconds since the scope started), current, peak (bytes). A headless Pi has no route to
any pane (pi-role drops them), so it reports nothing to anyone; its stdout is discarded."""

import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]


def main() -> None:
    out, role, cwd, brief = sys.argv[1:5]
    unit = f"octo-feather-test-{secrets.token_hex(4)}.scope"
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    p = subprocess.Popen(
        [*run, str(KIT / "scripts" / "pi-role"), role, "-p", brief],
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    uid = os.getuid()
    cg = Path(f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service/app.slice/{unit}")
    start = time.monotonic()
    with Path(out).open("a") as f:
        while p.poll() is None:
            try:
                cur = int((cg / "memory.current").read_text())
                peak = int((cg / "memory.peak").read_text())
            except (OSError, ValueError):
                time.sleep(0.1)
                continue
            line = {"unit": unit, "t": round(time.monotonic() - start, 1), "current": cur}
            f.write(json.dumps(line | {"peak": peak}) + "\n")
            f.flush()
            time.sleep(0.5)
    sys.stdout.write(f"{unit} exit {p.returncode} after {time.monotonic() - start:.1f} s\n")


if __name__ == "__main__":
    main()
