"""A gate run's scratch (#1511; the rules: scripts/octo-feather-scratch --help, the justfile's
check-tests): `just check-tests` in a throwaway copy of the kit (gate_recipes_first.py's: static
checks check-dashes and check-probe, test items tests/a.sh and tests/b.sh, a stand-in slot), its
factory dir the scenario's own (OCTO_FEATHER_SCRATCH), so its sweep never reaches the box's other
runs. check-probe and tests/b.sh each write their TMPDIR to the probe; with HOLD set b.sh says
`held` and sleeps.

exits (green, red, term): the copy's gate green, red (an em dash committed), or stopped by
SIGTERM to its process group while b.sh sleeps; the factory dir and the caller's TMPDIR after it.
killed: the copy's gate SIGKILLed with its group while b.sh sleeps, its root aged past the sweep's
minimum, then the next gate run.
"""

from __future__ import annotations

import os
import signal
import subprocess
import time
from pathlib import Path

from gate_recipes_first import DASH, gate_env, kit_copy
from scratch_roots import aged
from testkit import Scratch, main

B = """#!/usr/bin/env bash
echo "tmp $TMPDIR" >> "$PROBE"
[[ -z "${HOLD:-}" ]] || { echo held >> "$PROBE"; sleep 120; }
"""


def world(s: Scratch) -> tuple[Path, Path]:
    (s.root / "user-mise").mkdir()
    k = kit_copy(s)
    (k / "tests" / "b.sh").write_text(B)
    jf = k / "justfile"
    probe = '    @echo check-probe >> "$PROBE"\n'
    assert probe in jf.read_text(), "gate_recipes_first.py's check-probe changed"
    jf.write_text(jf.read_text().replace(probe, '    @echo "tmp $TMPDIR" >> "$PROBE"\n' + probe))
    s.git(k, "commit", "-qam", "b writes its TMPDIR")
    return k, s.root / "factory"


def env(s: Scratch, f: Path, **more: str) -> dict[str, str]:
    e = gate_env(s, s.root / "probe", OCTO_FEATHER_SCRATCH=str(f), **more)
    e.pop("OCTO_FEATHER_SCRATCH_ROOT", None)  # the kit gate's own root, never the copy's
    return e


def entries(d: Path) -> list[str]:
    return sorted(p.name for p in d.iterdir()) if d.exists() else []


def own(d: Path) -> list[str]:
    """D's entries but just's: just itself writes each shebang recipe to a dir justXXXXXX in its
    TMPDIR, which a signal leaves (#694's agent-session TMPDIR ticket)."""
    return [e for e in entries(d) if not e.startswith("just")]


def gate(s: Scratch, k: Path, f: Path, **more: str) -> tuple[int, str]:
    (s.root / "probe").write_text("")
    p = subprocess.run(
        ["just", "check-tests"],  # noqa: S607
        cwd=k,
        env=env(s, f, **more),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    return p.returncode, p.stdout


def held(s: Scratch, k: Path, f: Path) -> subprocess.Popen[str]:
    """The copy's gate started in a process group of its own, once b.sh sleeps in it."""
    (s.root / "probe").write_text("")
    out = (s.root / "out").open("w")
    p = subprocess.Popen(
        ["just", "check-tests"],  # noqa: S607
        cwd=k,
        env=env(s, f, HOLD="1"),
        stdout=out,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    for _ in range(1200):
        if "held" in (s.root / "probe").read_text().split():
            return p
        if p.poll() is not None:
            break
        time.sleep(0.1)
    os.killpg(p.pid, signal.SIGKILL)
    why = f"b.sh never held: {(s.root / 'out').read_text()}"
    raise AssertionError(why)


def item_tmp(s: Scratch) -> str:
    return next(
        ln[4:] for ln in (s.root / "probe").read_text().splitlines() if ln.startswith("tmp ")
    )


def exits(s: Scratch, how: str) -> None:
    """HOW: green, red (an em dash committed) or term (SIGTERM to its group while b.sh sleeps)."""
    k, f = world(s)
    caller_tmp = Path(s.env["TMPDIR"])
    before = own(caller_tmp)
    if how == "term":
        p = held(s, k, f)
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(timeout=120)
        out = (s.root / "out").read_text()
        for _ in range(100):  # the group's last process ends after the one waited for
            if not entries(f):
                break
            time.sleep(0.1)
    else:
        if how == "red":
            (k / "red.txt").write_text(f"one {DASH} dash\n")
            s.git(k, "add", "red.txt")
            s.git(k, "commit", "-qm", "red")
        rc, out = gate(s, k, f)
        assert (rc == 0) == (how == "green"), f"{how}: exit {rc}\n{out}"
    tmp = item_tmp(s)
    assert tmp.startswith(f"{f}/gate."), f"items' TMPDIR {tmp}, want a root in {f}\n{out}"
    assert entries(f) == [], f"{how} left {entries(f)}\n{out}"
    left = own(caller_tmp)
    assert left == before, f"{how} left in the caller's TMPDIR: {left}, before {before}"


def killed(s: Scratch) -> None:
    k, f = world(s)
    p = held(s, k, f)
    dead = item_tmp(s)
    os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    time.sleep(0.2)
    assert Path(dead).name in entries(f), f"want the killed run's root left: {entries(f)}"
    aged(dead)
    rc, out = gate(s, k, f)
    assert rc == 0, f"next run: exit {rc}\n{out}"
    said = [ln for ln in out.splitlines() if f"removed {dead} (" in ln]
    assert said, f"want the next run to name {dead} removed:\n{out}"
    assert " KB, gate;" in said[0] or " MB, gate;" in said[0], f"want its size: {said}"
    assert entries(f) == [], f"left {entries(f)}\n{out}"


if __name__ == "__main__":
    main(exits, killed)
