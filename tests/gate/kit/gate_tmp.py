"""The scenario of tests/gate/kit/test_gate_tmp.py, this file its command (testkit.main):
`octo-feather-gate full`'s /tmp note (its --help, full), never on the box's /tmp: the gate runs in
a user and mount namespace (`unshare -rm`) whose /tmp is a private dir of the scenario's (the
scenario's own path bound back into it), then a nested user namespace mapping this uid back, as
tests/gate/kit/scratch_blind.py enters one. The target: a git repo whose `just check` makes
/tmp/planted-by-gate-tmp and passes, its gate-budget.toml setting gate_asks_slot (no heavy slot
asked: the slot is its own scenarios'), its state dir the scenario's (testkit.Scratch).

note: the gate exits 0, its last line the note naming the planted entry."""

from __future__ import annotations

import os
import subprocess

from testkit import ROOT, Scratch, main

GATE = str(ROOT / "scripts" / "octo-feather-gate")
PLANT = "planted-by-gate-tmp"
JUSTFILE = f'check:\n    mkdir "/tmp/{PLANT}"\n'
# The namespace's root: the scenario's dir W bound back into a private /tmp at its own path, then
# CMD as this uid in a nested user namespace.
WORLD = r"""w="$1" uid="$2" gid="$3"; shift 3
p="$w/ptmp"; mkdir "$p"
case "$w/" in /tmp/*) r="${w#/tmp}"; mkdir -p "$p$r"; mount --bind "$w" "$p$r" ;; esac
mount --rbind "$p" /tmp
exec unshare -U --map-user="$uid" --map-group="$gid" "$@"
"""


def note(s: Scratch) -> None:
    t = s.root / "target"
    t.mkdir()
    (t / "justfile").write_text(JUSTFILE)
    (t / "gate-budget.toml").write_text("gate_asks_slot = true\n")
    s.git(t, "init", "-q")
    s.git(t, "add", "-A")
    s.git(t, "commit", "-qm", "target")
    argv = ["unshare", "-rm", "bash", "-c", WORLD, "_", str(s.root.resolve())]
    argv += [str(os.getuid()), str(os.getgid()), GATE, "full"]
    env = {k: v for k, v in s.env.items() if k != "OCTO_FEATHER_QC_CLAIMS"}
    p = subprocess.run(argv, cwd=t, env=env, capture_output=True, text=True, check=False)
    said = f"exit {p.returncode}\n{p.stdout}\n{p.stderr}"
    assert p.returncode == 0, said
    assert (s.root / "ptmp" / PLANT).is_dir(), said
    assert p.stdout.splitlines()[-1:] == [
        f"tmp: note: 1 new at /tmp's top level while the gate ran: {PLANT}"
    ], said


if __name__ == "__main__":
    main(note)
