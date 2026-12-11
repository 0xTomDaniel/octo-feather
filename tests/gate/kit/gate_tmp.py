"""The scenarios of tests/gate/kit/test_gate_tmp.py, this file their command (testkit.main):
`octo-feather-gate full` judging /tmp's top level around a target's full gate (#1709; its --help,
full), never on the box's /tmp. Each run is in a world of its own: a user, mount and PID namespace
(`unshare -rmpf --mount-proc`: its /proc holds only the namespace's processes) whose /tmp is a
private dir of the scenario's (the scenario's own path bound back into it), then a nested user
namespace mapping this uid back, as tests/gate/kit/scratch_blind.py enters one. The target: a git
repo whose `just check` makes /tmp/$PLANT when PLANT is set, its gate-budget.toml setting
gate_asks_slot (no heavy slot asked: the slot is its own scenarios'), its state dir the
scenario's (testkit.Scratch).

alone: the gate the only process tree of this user in its world. Without PLANT: exit 0, saying
no new entry at /tmp's top level. With PLANT: exit 1, one stderr line naming /tmp/<PLANT> left by
this run, and the entry there.

beside: as alone with PLANT, but a process of this user (a sleep the namespace's first process
started) runs beside the gate, outside its tree: exit 0, one note naming the new entry, not
judged the run's, and the process beside it."""

from __future__ import annotations

import os
import subprocess
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main

if TYPE_CHECKING:
    from pathlib import Path

GATE = str(ROOT / "scripts" / "octo-feather-gate")
JUSTFILE = 'check:\n    if [ -n "${PLANT:-}" ]; then mkdir "/tmp/$PLANT"; fi; echo checked\n'
PLANT = "planted-by-gate-tmp"
TOP = "/tmp's top level"  # noqa: S108  the words naming it in the gate's lines
# The namespace's first process (root there): the scenario's dir W bound back into a private /tmp
# at its own path, then CMD as this uid in a nested user namespace, BESIDE (when set) a process
# of this user beside it, outside its tree.
WORLD = r"""w="$1" uid="$2" gid="$3" beside="$4"; shift 4
p="$w/ptmp"; mkdir "$p"
case "$w/" in /tmp/*) r="${w#/tmp}"; mkdir -p "$p$r"; mount --bind "$w" "$p$r" ;; esac
mount --rbind "$p" /tmp
[ -z "$beside" ] || { sleep 120 & }
unshare -U --map-user="$uid" --map-group="$gid" "$@"; rc=$?
[ -z "$beside" ] || kill $!
exit "$rc"
"""


def target(s: Scratch) -> Path:
    t = s.root / "target"
    t.mkdir()
    (t / "justfile").write_text(JUSTFILE)
    (t / "gate-budget.toml").write_text("gate_asks_slot = true\n")
    s.git(t, "init", "-q")
    s.git(t, "add", "-A")
    s.git(t, "commit", "-qm", "target")
    return t


def gate(s: Scratch, t: Path, *, plant: str = "", beside: bool = False) -> tuple[int, str, str]:
    """`octo-feather-gate full` in T, in the scenario's world (the docstring): exit, out, err."""
    w = str(s.root.resolve())
    argv = ["unshare", "-rmpf", "--mount-proc", "bash", "-c", WORLD, "_", w]
    argv += [str(os.getuid()), str(os.getgid()), "1" if beside else "", GATE, "full"]
    env = {k: v for k, v in s.env.items() if k != "OCTO_FEATHER_QC_CLAIMS"}
    p = subprocess.run(
        argv, cwd=t, env=env | {"PLANT": plant}, capture_output=True, text=True, check=False
    )
    return p.returncode, p.stdout, p.stderr


def alone(s: Scratch) -> None:
    t = target(s)
    rc, out, err = gate(s, t)
    said = f"exit {rc}\n{out}\n{err}"
    assert rc == 0, said
    assert "checked" in out, said
    assert "tmp: no new entry at /tmp's top level\n" in out, said
    rc, out, err = gate(s, t, plant=PLANT)
    said = f"exit {rc}\n{out}\n{err}"
    want = f"octo-feather-gate full: /tmp/{PLANT}: left at /tmp's top level by this run"
    assert rc == 1, said
    assert next(ln for ln in err.splitlines() if TOP in ln).startswith(want), said
    assert (s.root / "ptmp" / PLANT).is_dir(), said


def beside(s: Scratch) -> None:
    rc, out, err = gate(s, target(s), plant=PLANT, beside=True)
    said = f"exit {rc}\n{out}\n{err}"
    assert rc == 0, said
    notes = [ln for ln in out.splitlines() if ln.startswith("tmp: note: ")]
    assert len(notes) == 1, said
    assert "1 new at /tmp's top level, not judged this run's" in notes[0], said
    assert "(sleep)" in notes[0], said
    assert notes[0].endswith(f": {PLANT}"), said
    assert TOP not in err, said


if __name__ == "__main__":
    main(alone, beside)
