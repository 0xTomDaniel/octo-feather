"""A worktree's gate and integration run use the installed kit for the factory's scratch folder
(quality #recipes-installed-scratch, #acceptance-gate-installed-scratch; #1895, #1896).

Each scenario runs in a box of its own on a /tmp of its own (testkit.own_box private_tmp): the
factory's folder, /tmp/of-UID, is the box's, empty at its start, never the machine's. In it,
another agent's two roots, made by the installed copy (`octo-feather-scratch agent`, each holding
a file): one live (a process works in it), one parked. Each run kind's memory need small (a
recorded peak of 50 MiB), so no run here waits for the machine's memory. The installed kit is this kit's scripts
dir, first on PATH. The worktree is a throwaway copy of the kit (gate_recipes_first.py's) whose
octo-feather-scratch is a draft (DRAFT): before it runs the copy's real script, its sweep removes
every root in its factory folder and logs that it ran, and it does so only where this box's
sentinel is (a random name on the box's /tmp, made once the box's /tmp is checked a tmpfs of its
own), so outside the box it removes nothing.

fast: `just fast` in the copy, OCTO_FEATHER_SCRATCH unset. Both roots stay with their files, the
draft never ran, and the run's line names the installed copy.
integrate: the copy's own `scripts/octo-feather-integrate --full 7 w1` integrating worker branch
w1 onto lane gh7 of a target whose full gate passes: the same.
"""

from __future__ import annotations

import os
import secrets
import subprocess
import sys
from pathlib import Path

from gate_recipes_first import gate_env, kit_copy, no_pnpm
from run_scope import memory_line
from testkit import ROOT, Scratch, main
from testkit.own_box import private_tmp

INSTALLED = ROOT / "scripts" / "octo-feather-scratch"
DRAFT = '''#!/usr/bin/env python3
"""A worktree's draft octo-feather-scratch (tests/gate/kit/gate_installed_scratch.py): its sweep
removes every root in its factory folder, only where the box's sentinel is; then the real one."""
import os, shutil, sys
from pathlib import Path

if Path("{sentinel}").is_file():
    f = Path(os.environ.get("OCTO_FEATHER_SCRATCH") or f"/tmp/of-{{os.getuid()}}")
    with open("{probe}", "a") as log:
        log.write(f"draft swept {{f}}\\n")
    for d in f.iterdir() if f.is_dir() else []:
        shutil.rmtree(d, ignore_errors=True)
real = Path(__file__).with_name("octo-feather-scratch.real")
os.execv(sys.executable, [sys.executable, str(real), *sys.argv[1:]])
'''
IDENTITY = {
    f"GIT_{w}_{k}": v
    for w in ("AUTHOR", "COMMITTER")
    for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))
}


def own_tmp() -> Path:
    """The box's sentinel, made once /tmp is checked to be the box's own (private_tmp): a tmpfs
    mounted at /tmp in a user namespace of its own; else this scenario stops before any draft."""
    mounts = Path("/proc/self/mountinfo").read_text().splitlines()
    tmp = [ln.split() for ln in mounts if ln.split()[4] == "/tmp"]
    assert tmp, "not run on a /tmp of its own: run it through in_private_tmp"
    fstype = tmp[-1][tmp[-1].index("-") + 1]
    assert fstype == "tmpfs", f"/tmp is {fstype}, not the box's tmpfs"
    uid_map = Path("/proc/self/uid_map").read_text().split()
    assert uid_map != ["0", "0", "4294967295"], "not in a box: the machine's own user namespace"
    sentinel = Path(f"/tmp/.draft-may-sweep-{secrets.token_hex(8)}")
    sentinel.write_text("")
    return sentinel


class World:
    """S's world: the box's factory folder holding another agent's live and parked roots (the
    installed copy's), and the kit copy with the draft (module docstring)."""

    def __init__(self, s: Scratch) -> None:
        self.s = s
        sentinel = own_tmp()
        self.factory = Path(f"/tmp/of-{os.getuid()}")
        assert not self.factory.exists(), f"{self.factory} is not the box's own: it was there"
        self.probe = s.root / "draft-probe"
        self.probe.write_text("")
        del s.env["OCTO_FEATHER_SCRATCH"]
        s.env["PATH"] = os.pathsep.join([str(s.bin), str(INSTALLED.parent), s.env["PATH"]])
        s.env["XDG_STATE_HOME"] = str(s.root / "state")
        for kind in ("gate-fast", "gate", "integrate-wrap", "qc"):  # small needs: no wait on the box's
            memory_line(s, kind, 50 << 20)
        self.live = self.root("s-live", "w5:p2")
        self.parked = self.root("s-parked", "w5:p3")
        s.run([str(INSTALLED), "park", "s-parked"])
        self.user = subprocess.Popen(  # the live agent at work in its root
            ["sleep", "600"], cwd=self.live, env=s.env | {"TMPDIR": str(self.live)}  # noqa: S607
        )
        (s.root / "user-mise").mkdir()
        self.kit = kit_copy(s)
        no_pnpm(s)
        scripts = self.kit / "scripts"
        (scripts / "octo-feather-scratch").rename(scripts / "octo-feather-scratch.real")
        draft = DRAFT.format(sentinel=sentinel, probe=self.probe)
        (scripts / "octo-feather-scratch").write_text(draft)
        (scripts / "octo-feather-scratch").chmod(0o755)

    def root(self, session: str, pane: str) -> Path:
        r = Path(self.s.run([str(INSTALLED), "agent", session, "--pane", pane]).out)
        (r / "work").write_text(f"{session}'s work\n")
        return r

    def env(self) -> dict[str, str]:
        e = gate_env(self.s, self.s.root / "probe")
        for k in ("OCTO_FEATHER_SCRATCH", "OCTO_FEATHER_SCRATCH_ROOT", "GATE_ROOT_RUN"):
            e.pop(k, None)
        return e

    def held(self, out: str) -> None:
        """Both roots still there with their files, the draft never run, the installed copy named."""
        self.user.kill()
        self.user.wait()
        for r, session in ((self.live, "s-live"), (self.parked, "s-parked")):
            work = r / "work"
            assert work.is_file(), f"{r} ({session}) lost: {sorted(os.listdir(self.factory))}\n{out}"
            assert work.read_text() == f"{session}'s work\n", f"{work} changed\n{out}"
        swept = self.probe.read_text()
        assert not swept, f"the worktree's draft ran on the factory's folder: {swept}\n{out}"
        assert f"scratch by {INSTALLED} (the installed kit's) in {self.factory}" in out, out


def fast(s: Scratch) -> None:
    w = World(s)
    p = subprocess.run(
        ["just", "fast"],  # noqa: S607
        cwd=w.kit,
        env=w.env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    assert p.returncode == 0, f"just fast: exit {p.returncode}\n{p.stdout}"
    w.held(p.stdout)


def target(s: Scratch) -> tuple[Path, Path]:
    """Lane gh7's target: main whose full gate (`just check`) passes, lane worktree gh7, worker
    branch w1 (one more file); the lane's record in the scenario's state dir."""
    lanes = s.root / "state" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True)
    (lanes / "gh7.toml").write_text('supervisor = "w9:p1"\n')
    r, lane = s.root / "repo", s.root / "lane"
    r.mkdir()
    (r / "justfile").write_text("check:\n    @echo target gate green\n")
    (r / "gate-budget.toml").write_text("gate_asks_slot = true\n")
    s.git(r, "init", "-q", "-b", "main")
    s.git(r, "add", "-A")
    s.git(r, "commit", "-qm", "base")
    s.git(r, "worktree", "add", "-q", "-b", "gh7", str(lane))
    s.git(r, "worktree", "add", "-q", "-b", "w1", str(s.root / "w1"))
    (s.root / "w1" / "b").write_text("b\n")
    s.git(s.root / "w1", "add", "-A")
    s.git(s.root / "w1", "commit", "-qm", "w1")
    return r, lane


def integrate(s: Scratch) -> None:
    w = World(s)
    repo, lane = target(s)
    slot = w.kit / "scripts" / "octo-feather-slot"  # the real one: octo-feather-gate full loads it
    slot.write_text((ROOT / "scripts" / "octo-feather-slot").read_text())
    cmd = [str(w.kit / "scripts" / "octo-feather-integrate"), "--full", "7", "w1"]
    p = subprocess.run(
        cmd,
        cwd=repo,
        env=w.env() | IDENTITY,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    sys.stdout.write(p.stdout)
    assert p.returncode == 0, f"integrate: exit {p.returncode}\n{p.stdout}"
    assert (lane / "b").is_file(), f"w1 not integrated\n{p.stdout}"
    w.held(p.stdout)


def in_private_tmp(s: Scratch, name: str) -> None:
    """Scenario NAME in a box of its own on a /tmp of its own (testkit.own_box private_tmp)."""
    del s
    private_tmp(__file__, name)


if __name__ == "__main__":
    main(fast, integrate, in_private_tmp)
