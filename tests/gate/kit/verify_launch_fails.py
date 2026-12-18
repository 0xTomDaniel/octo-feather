"""A target's verify skill launched with its run state folder not writable (quality spec
#acceptance-verify-launch-fails): each template's verify-app in a new repo (testkit/template.py's
Repo, its packages installed as `just setup` installs them), and the kit's own
verify-octo-feather. The launch exits non-zero, its stderr naming the folder it could not write,
and the box's process table then holds no process from that launch: none in the session the
launch was started as the leader of, none carrying the environment mark the launch was given
(a process that leaves the session still inherits it).
"""

from __future__ import annotations

import contextlib
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from testkit import ROOT, Scratch, main
from testkit.template import Repo

if TYPE_CHECKING:
    from collections.abc import Mapping

MARK = "VERIFY_LAUNCH_FAILS_MARK"


def left(leader: int, mark: bytes) -> list[str]:
    """Each process now on the box from the launch led by LEADER: in its session (/proc's stat,
    field 6) or holding MARK in its environment; its pid and command line. A process this user
    cannot read is not this test's."""
    found: list[str] = []
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            stat = (d / "stat").read_text()
            env = (d / "environ").read_bytes().split(b"\0")
            cmd = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:  # gone, or another user's
            continue
        state, _ppid, _pgrp, session = stat.rsplit(")", 1)[1].split()[:4]
        if state != "Z" and (int(session) == leader or mark in env):
            found.append(f"{d.name}: {cmd}")
    return found


def launch_refused(s: Scratch, helper: Path, cwd: Path, dirs: Mapping[str, str]) -> None:
    """HELPER's `launch` in CWD, its run state folder (env DIRS["run"]) an existing folder no
    one may write (mode 0555) and its evidence folder (DIRS["evidence"]) a writable one: exits
    non-zero, its stderr naming the run state folder, and leaves no process running."""
    run, evidence = s.root / "run-state", s.root / "evidence"
    run.mkdir(mode=0o555)
    run.chmod(0o555)  # past the umask
    evidence.mkdir()
    probe = run / "probe"
    with contextlib.suppress(PermissionError):
        probe.write_bytes(b"")
    assert not probe.exists(), f"{run} is writable at mode 0555 (run as root?): no premise"
    mark = f"{MARK}={s.root}"
    env = {**s.env, dirs["run"]: str(run), dirs["evidence"]: str(evidence), MARK: str(s.root)}
    out, err = s.root / "launch.out", s.root / "launch.err"
    # Files, not pipes: a process the launch left holding a pipe would hang the read.
    with out.open("w") as o, err.open("w") as e:
        p = subprocess.Popen(
            [str(helper), "launch"], cwd=cwd, env=env, stdout=o, stderr=e, start_new_session=True
        )
        rc = p.wait()
    said = f"exit {rc}\nstdout: {out.read_text()}\nstderr: {err.read_text()}"
    assert rc != 0, f"launch with its run state folder unwritable passed: {said}"
    want = f"{helper.name}: cannot write run state folder: {run}"
    assert want in err.read_text().splitlines(), f"launch did not name {run}: {said}"
    still = left(p.pid, mark.encode())
    assert not still, f"launch left processes running: {still}"


def verify_app(s: Scratch, lang: str) -> None:
    """A new LANG repo's verify-app (its stdout and exit as a user's shell shows them)."""
    r = Repo(s, lang)
    helper = r.dir / ".agents" / "skills" / "verify-app" / "scripts" / "verify-app"
    launch_refused(
        s, helper, r.dir, {"run": "VERIFY_APP_RUN_DIR", "evidence": "VERIFY_APP_EVIDENCE_DIR"}
    )


def verify_octo_feather(s: Scratch) -> None:
    """The kit's verify-octo-feather, both folders set (neither defaulted to a scratch root of
    the checkout's)."""
    helper = ROOT / ".agents" / "skills" / "verify-octo-feather" / "scripts" / "verify-octo-feather"
    dirs = {"run": "VERIFY_OCTO_FEATHER_RUN_DIR", "evidence": "VERIFY_OCTO_FEATHER_EVIDENCE_DIR"}
    launch_refused(s, helper, ROOT, dirs)


if __name__ == "__main__":
    main(verify_app, verify_octo_feather)
