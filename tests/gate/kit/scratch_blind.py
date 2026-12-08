"""The scenario of tests/gate/kit/test_scratch_blind.py, this file its command (testkit.main):
octo-feather-scratch run where its /proc scan is blind (#1602), as tests/lib/user-mise.sh's fixture
runs a gate: a real user namespace (`unshare -rmn`, then `unshare -U --map-user` back to this uid),
the dir holding a checkout mounted over by an empty tmpfs. The factory dir is the scenario's own
(OCTO_FEATHER_SCRATCH, testkit.Scratch), never the box's.

blind: in one factory, an agent root whose agent (a process, TMPDIR the root, as herdr-spawn gives
Pi) lives, a live run's root and a checkout's root, the first two aged 20 minutes (past MIN_AGE),
and three kept roots of kind k. In the namespace: `run k` keeping a fourth (its sweep, keep's
sweep and its own end; its command's last stderr line LAST), then `close` of the live agent's
session. Each of the three roots stays; the oldest kept root, over the bound, goes (its lock alone
proves it); the sweep and the close each say, in one line, that the scan is blind and why; the
run's end leaves its own root unsaid, so the run's last stderr line is its command's (qc reads it
as the step a demo could not run)."""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

from testkit import ROOT, Scratch, main

CMD = str(ROOT / "scripts" / "octo-feather-scratch")
MARKER = ".octo-feather-scratch.json"  # the marker (octo-feather-scratch --help, Files)
AGED = 20 * 60  # seconds: past MIN_AGE (octo-feather-scratch --help, sweep)
KEEP = 'mkdir "$TMPDIR/ev" && "$0" keep "$TMPDIR/ev"'  # $0: the command, CMD
LAST = "demo: a step it needs could not run here"


def aged(root: Path) -> None:
    then = time.time() - AGED
    os.utime(root / MARKER, (then, then))


def in_namespace(s: Scratch, over: Path, *cmd: str) -> subprocess.CompletedProcess[str]:
    """CMD as tests/lib/user-mise.sh runs its fixture: a user, mount and network namespace whose
    root mounts an empty tmpfs over OVER, then a nested user namespace mapping this uid back."""
    nested = 'mount -t tmpfs none "$1" && shift && '
    nested += 'exec unshare -U --map-user="$1" --map-group="$2" "${@:3}"'
    argv = ["unshare", "-rmn", "bash", "-c", nested, "_", str(over)]
    argv += [str(os.getuid()), str(os.getgid()), *cmd]
    return subprocess.run(argv, env=s.env, capture_output=True, text=True, check=False)


def blind(s: Scratch) -> None:
    s.env.pop("OCTO_FEATHER_SCRATCH_ROOT", None)
    f = Path(s.env["OCTO_FEATHER_SCRATCH"])
    session = f"blind-{os.getpid()}"
    agent_root = Path(s.run([CMD, "agent", session, "--pane", "wX:p1"]).out)
    co = s.home / "co"
    co.mkdir()
    co_root = Path(s.run([CMD, "checkout", "verify", str(co)]).out)
    kept = [
        Path(s.run([CMD, "run", "k", "--", "sh", "-c", KEEP, CMD]).out).parent for _ in range(3)
    ]
    pipe = subprocess.PIPE
    run_cmd = [CMD, "run", "gate", "--", "sh", "-c", 'echo "$TMPDIR"; exec cat']
    pi = s.env | {"TMPDIR": str(agent_root)}  # the agent's env, as herdr-spawn gives Pi
    with (
        subprocess.Popen(["/bin/cat"], env=pi, stdin=pipe) as agent,
        subprocess.Popen(run_cmd, env=s.env, stdin=pipe, stdout=pipe, text=True) as run,
    ):
        assert run.stdout is not None
        run_root = Path(run.stdout.readline().strip())
        assert run_root.parent == f, f"run root {run_root}: want it in {f}"
        for r in (agent_root, run_root):
            aged(r)
        last = f'echo "$TMPDIR"; {KEEP} && echo "{LAST}" >&2'
        ran = in_namespace(s, s.home, CMD, "run", "k", "--", "sh", "-c", last, CMD)
        closed = in_namespace(s, s.home, CMD, "close", session)
        said = f"run k: exit {ran.returncode}\n{ran.stderr}\n"
        said += f"close: exit {closed.returncode}\n{closed.stderr}"
        alive = agent.poll() is None and run.poll() is None
        roots = {"agent": agent_root, "run": run_root, "checkout": co_root}
        gone = [f"{what} root {r}" for what, r in roots.items() if not r.is_dir()]
        assert agent.stdin is not None
        assert run.stdin is not None
        agent.stdin.close()
        run.stdin.close()
    assert alive, f"the agent or the run ended early: {said}"
    assert ran.returncode == 0, said
    assert closed.returncode == 0, said
    assert not gone, f"removed by a blind sweep: {', '.join(gone)}: {said}"
    assert not kept[0].exists(), f"oldest kept root {kept[0]}, over the bound, left: {said}"
    assert all(k.is_dir() for k in kept[1:]), said
    blinds = [ln for ln in ran.stderr.splitlines() if "/proc scan is blind" in ln]
    swept = [ln for ln in blinds if ln.startswith("octo-feather-scratch: sweep: ")]
    assert swept, f"no sweep line naming why: {said}"
    assert all("in a user namespace" in ln for ln in swept), said
    assert ran.stderr.splitlines()[-1:] == [LAST], f"want its command's line last: {said}"
    own = Path(ran.stdout.splitlines()[0])
    assert own.parent == f, f"run k's root {own}: want it in {f}"
    assert own.is_dir(), f"run k's own root {own} removed at its blind end: {said}"
    told = [ln for ln in closed.stderr.splitlines() if "/proc scan is blind" in ln]
    left = f"octo-feather-scratch: {agent_root} left: "
    assert [ln[: len(left)] for ln in told] == [left], f"want the close to name it left: {said}"


if __name__ == "__main__":
    main(blind)
