#!/usr/bin/env python3
"""Stand-in for the box's systemd user manager (which the kit does not own), answering as
`busctl`, `systemctl` or `systemd-run` by the name it runs under, for tests that spawn, close or
park an agent but do not prove its scope (that is end to end: tests/gate/kit/agent_scope.py, the
real manager), or start a transient unit.

busctl: a `--user call ... StartTransientUnit ...` is queued, as systemd answers it (the job's
object path). systemctl: `--user is-active [-q] UNIT` reads every unit active; `--user stop UNIT`
succeeds; `--user is-system-running` prints `running` (with FAKE_SYSTEMD_OFFLINE set, `offline`,
exit 1: no manager answers). Any other call fails (exit 1, naming it). With FAKE_SYSTEMD_LOG set,
each call is appended there first, one line of its name and args, so a test can assert one never
happened.

systemd-run (not in testkit FAKES: agent_scope.py runs the real one; a scenario links it itself):
`--user [--quiet] [--collect] --unit=U [--working-directory=D] [-p K=V]... [--setenv=K=V]... --
CMD...` returns at once, as systemd queues a transient service, and the unit runs detached (its
own session): CMD in D with only the --setenv environment (a unit never inherits its starter's),
its stdout and stderr appended to the file `-p StandardOutput=append:F` names, stopped past `-p
RuntimeMaxSec=N`; then its `-p ExecStopPost=` command line, as systemd runs a stop hook after any
end, bounded by `-p TimeoutStopSec=S` (default 90, systemd's), with SERVICE_RESULT (success,
exit-code, timeout), EXIT_CODE (exited, killed) and EXIT_STATUS (the exit status or the signal)
set. FAKE_SYSTEMD_KILLED set in systemd-run's environment: CMD
outlives its runtime limit, so the unit is killed at its limit (the stand-in runs no CMD; result
timeout, killed TERM). FAKE_SYSTEMD_RUN_FAILS set: the manager refuses the unit, as systemd-run
does (`Failed to start transient service unit: ...` on stderr, exit 1), and nothing runs. With
FAKE_SYSTEMD_LOG set, each unit's end is logged there too (`unit U
ended RESULT`), after its hook, and the unit holds the lock `FAKE_SYSTEMD_LOG.U.lock` (flock,
exclusive) from systemd-run's return until that line is written, so a test waits for its end by
taking it (testkit.unit_ended); a unit U started while one runs is refused, as systemd refuses it
(`Failed to start transient service unit: Unit U.service already exists.`, exit 1). With
TESTKIT_MONOTONIC in the unit's environment, its command runs on the testkit's monotonic clock
(testkit.Monotonic: clock/sitecustomize.py first on its PYTHONPATH); its stop hook and the
stand-in itself keep the real one, so RuntimeMaxSec still bounds the unit. CMD and the hook each
run in a process group of their own (the unit's cgroup's stand-in), stopped as systemd stops a
unit: SIGTERM then SIGCONT to the group (a stopped process ends too), SIGKILL TimeoutStopSec
later; so a unit ends, its end logged and its lock let go, within RuntimeMaxSec plus three times
TimeoutStopSec (CMD's stop, the hook's run, its stop), whatever its processes do.
"""

import contextlib
import fcntl
import json
import os
import shlex
import signal
import subprocess
import sys
from pathlib import Path
from typing import TypedDict, cast


class Spec(TypedDict):
    """One unit as systemd-run was asked for it."""

    unit: str
    cmd: list[str]
    cwd: str
    props: dict[str, str]
    env: dict[str, str]
    killed: bool
    log: str


name, a = Path(sys.argv[0]).name, sys.argv[1:]


def note(line: str) -> None:
    if log := os.environ.get("FAKE_SYSTEMD_LOG"):
        with Path(log).open("a") as f:
            f.write(line + "\n")


def start(a: list[str]) -> None:
    """systemd-run --user ... -- CMD: the unit, its spec to a detached runner (this file)."""
    cut = a.index("--")
    opts, cmd = a[:cut], a[cut + 1 :]
    unit, cwd = "", "/"
    props, env = dict[str, str](), dict[str, str]()
    it = iter(opts[1:])
    for x in it:
        if x == "-p":
            k, _, v = next(it).partition("=")
            props[k] = v
        elif x.startswith("--setenv="):
            k, _, v = x.removeprefix("--setenv=").partition("=")
            env[k] = v
        elif x.startswith("--unit="):
            unit = x.removeprefix("--unit=")
        elif x.startswith("--working-directory="):
            cwd = x.removeprefix("--working-directory=")
        elif x not in ("--quiet", "--collect"):
            sys.exit(f"systemd stand-in: unhandled: systemd-run option {x}")
    killed = bool(os.environ.get("FAKE_SYSTEMD_KILLED"))
    log = os.environ.get("FAKE_SYSTEMD_LOG", "")
    spec = Spec(unit=unit, cmd=cmd, cwd=cwd, props=props, env=env, killed=killed, log=log)
    io = subprocess.DEVNULL
    runner = [sys.executable, str(Path(__file__).resolve()), "--run-unit", json.dumps(spec)]
    with Path(f"{log}.{unit}.lock" if log else os.devnull).open("a") as held:
        if log:
            try:
                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                sys.exit(
                    f"Failed to start transient service unit: Unit {unit}.service already exists."
                )
        # the runner inherits the lock and holds it until the unit's end is logged
        subprocess.Popen(
            runner,
            stdin=io,
            stdout=io,
            stderr=io,
            start_new_session=True,
            pass_fds=(held.fileno(),),
        )


def stopped(p: subprocess.Popen[bytes], grace: float) -> str:
    """P's process group stopped as systemd stops a unit's: SIGTERM then SIGCONT, SIGKILL past
    GRACE s; the signal that ended P."""
    for sig in (signal.SIGTERM, signal.SIGCONT):
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, sig)
    try:
        p.wait(grace)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        return "KILL"
    return "TERM"


def run_unit(spec: Spec) -> None:
    """The detached unit (start's docstring)."""
    props, env, cwd = spec["props"], spec["env"], spec["cwd"]
    grace = float(props.get("TimeoutStopSec", "90") or 90)
    out_to = props.get("StandardOutput", "").removeprefix("append:")
    with Path(out_to or os.devnull).open("a") as out:
        if spec["killed"]:
            result, code, status = "timeout", "killed", "TERM"
        else:
            cmd = spec["cmd"]
            limit = float(props.get("RuntimeMaxSec", "0") or 0) or None
            io = subprocess.DEVNULL
            run = env
            if env.get("TESTKIT_MONOTONIC"):
                clock = Path(__file__).resolve().parent / "clock"
                path = [str(clock), *filter(None, env.get("PYTHONPATH", "").split(os.pathsep))]
                run = env | {"PYTHONPATH": os.pathsep.join(path)}
            p = subprocess.Popen(
                cmd, cwd=cwd, env=run, stdin=io, stdout=out, stderr=out, start_new_session=True
            )
            try:
                rc = p.wait(limit)
                result, code, status = ("success" if rc == 0 else "exit-code"), "exited", str(rc)
            except subprocess.TimeoutExpired:
                result, code, status = "timeout", "killed", stopped(p, grace)
        hook = props.get("ExecStopPost")
        if hook:
            ended = {"SERVICE_RESULT": result, "EXIT_CODE": code, "EXIT_STATUS": status}
            h = subprocess.Popen(
                shlex.split(hook),
                cwd=cwd,
                env=env | ended,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=out,
                start_new_session=True,
            )
            try:
                h.wait(grace)
            except subprocess.TimeoutExpired:
                stopped(h, grace)
    if spec["log"]:
        with Path(spec["log"]).open("a") as f:
            f.write(f"unit {spec['unit']} ended {result}\n")


if a[:1] == ["--run-unit"]:
    run_unit(cast("Spec", json.loads(a[1])))
    sys.exit(0)
note(" ".join([name, *a]))
if name == "busctl" and a[:2] == ["--user", "call"] and "StartTransientUnit" in a:
    sys.stdout.write('o "/org/freedesktop/systemd1/job/1"\n')
elif name == "systemctl" and a[:2] in (["--user", "is-active"], ["--user", "stop"]):
    pass
elif name == "systemctl" and a == ["--user", "is-system-running"]:
    offline = bool(os.environ.get("FAKE_SYSTEMD_OFFLINE"))
    sys.stdout.write("offline\n" if offline else "running\n")
    sys.exit(1 if offline else 0)
elif name == "systemd-run" and a[:1] == ["--user"] and "--" in a:
    if os.environ.get("FAKE_SYSTEMD_RUN_FAILS"):
        sys.exit("Failed to start transient service unit: Unit already exists.")
    start(a)
else:
    sys.exit(f"systemd stand-in: unhandled: {name} {' '.join(a)}")
