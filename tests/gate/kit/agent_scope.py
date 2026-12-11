"""Every agent runs in its own systemd user scope, and plain herdr-close ends only the closed
panes' scopes (#1000; owner ruling 2026-11-14, #739), end to end against the box's real systemd
user manager (the scope is what this proves), through the commands with the testkit's Herdr
stand-in (testkit/herdr.py, its FAKE_HERDR world) and real processes standing in for agents.

herdr-spawn adopts the new pane's shell into octo-feather-agent-PANE-N.scope before it starts
Pi, its role and name on it, so the memory admission names it (`octo-feather-scratch need --role`,
#1621); with no reachable user manager it refuses, exit 69, naming the need and busctl's own
failure, the tab closed. `herdr-close w1:t1` over an owned pane whose Pi already exited (its
shell and a detached, reparented job left in its scope) prints `tab=w1:t1 tab_close_rc=0
killed=N` and the job is gone, while a process outside any scope tagged HERDR_TAB_ID=w1:t1 of
the same session lives on: herdr-close reads no environ. Each scope a scenario makes is stopped
when it ends, pass or fail, from the moment it exists. close_foreign and park_foreign put the
pane's shell in a probe scope octo-feather-agent-probe-<hex>.scope (a name no agent has; whose
scope is a pane's own: herdr-comms SKILL.md, Close an agent or a lane space; #1070); the unowned
scenarios in a scope named for no agent, octo-feather-test-<hex>.scope, never the runner's own
(a runner adopted for pane w1:p1 would otherwise be that pane's scope). Each agent scope a scenario
makes by hand carries its factory dir, as herdr-spawn's do (ours), so the box's memory admission
never reckons or names it (#1707).

`herdr-close --park w1:p1` (#1001), the rule herdr-comms SKILL.md, Park an idle agent, states:
park_owned (the demo), park_unowned, park_rewritten, park_refused and park_malformed drive it.

The scope's out-of-memory preference (#1557; rule: herdr-comms SKILL.md, Spawn an agent):
spawn_preferred (the demo) reads each spawned role's scope members' oom_score_adj from /proc, its
class's value from the director's ruling on #1557, above the user manager's; oom_one_child sets a
64 MiB MemoryMax (no swap) on one live agent scope, and a child of its pane allocating past it is
killed by the kernel there, alone, while that agent's shell, its scope, a sibling scope and the
user manager live on.

An agent's memory peak at its close and park (#1605; the record and its file: herdr_scope.py
close, octo-feather-scratch --help, Space): close_peak (the demo) closes a spawned implementer
whose Pi stand-in holds 64 MiB; close_space_peaks closes a space of an implementer and a
supervisor, each recorded, and `octo-feather-scratch need worker` the same after as before
(a worker run measured, worker the implementer's class); park_owned's park records ended park;
close_unreadable puts the pane's own scope in a slice without the memory controller
(MemoryAccounting=no: no memory.peak, as a kernel before 5.19; exit 77, skipped, where the user
manager gives it the controller anyway), and close_owned's pane has no
Pi (no role): each named, nothing recorded; close_unowned records nothing."""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import ROOT, Scratch, main, unroute

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping

ASSETS = ROOT / ".agents" / "skills" / "herdr-comms" / "assets"
SCRATCH = str(ROOT / "scripts" / "octo-feather-scratch")
MIB = 1 << 20
# A Pi stand-in holding 64 MiB, its pid written to READY once it holds it.
HOLD = "import os, time; b = b'\\1' * (64 << 20); open(os.environ['READY'], 'w').write(str(os.getpid())); time.sleep(300)"  # noqa: E501


def peak_lines(s: Scratch) -> list[dict[str, object]]:
    """The scratch peaks file's lines (octo-feather-scratch --help, Space: the state dir, under
    the scenario's HOME); [] with none."""
    f = s.home / ".local" / "state" / "octo-feather" / "scratch-peaks.jsonl"
    lines = f.read_text().splitlines() if f.is_file() else []
    return [cast("dict[str, object]", json.loads(x)) for x in lines]


def pi_in(s: Scratch, d: Path, pane: str) -> None:
    """A Pi stand-in (HOLD) typed into spawned PANE of world D, so its shell's child in its scope,
    with the role and session herdr-spawn gave the tab, and named as PANE's Pi to Herdr."""
    env = cast("dict[str, str]", json.loads((d / "agents.json").read_text())[pane]["env"])
    session = env["OCTO_FEATHER_SESSION_ID"]
    ready = s.root / f"pi-{pane}"
    tagged = f"OCTO_FEATHER_ROLE={env['OCTO_FEATHER_ROLE']} OCTO_FEATHER_SESSION_ID={session}"
    run = f'exec env READY="{ready}" {tagged} "{sys.executable}" -c "{HOLD}" --session-id {session}'
    (d / f"run-{pane}").write_text(run + "\n")
    pi = read_pid(ready)
    agents = json.loads((d / "agents.json").read_text())
    agents[pane]["pi_pid"] = pi
    (d / "agents.json").write_text(json.dumps(agents))


def world(s: Scratch, agents: Mapping[str, Mapping[str, object]]) -> Path:
    """S's Herdr world holding AGENTS, the caller's Herdr and kit vars cleared, and the box's
    real busctl and systemctl first (not the testkit's systemd stand-ins)."""
    d = s.root / "herdr"
    d.mkdir(exist_ok=True)
    (d / "agents.json").write_text(json.dumps(agents))
    unroute(s)
    s.env["FAKE_HERDR"] = str(d)
    for name in ("busctl", "systemctl"):
        (s.bin / name).unlink(missing_ok=True)
    return d


def show(line: str) -> None:
    """One observation on stdout, for the qc demo's output."""
    sys.stdout.write(line + "\n")


def scope_of(pid: int) -> str:
    """PID's cgroup (its scope's path), or '' once it is gone."""
    try:
        return next(
            x[3:]
            for x in Path(f"/proc/{pid}/cgroup").read_text().splitlines()
            if x.startswith("0::")
        )
    except (OSError, StopIteration):
        return ""


# The label naming a kit scope's factory dir (herdr_scope.py FACTORY_ATTR): written as the product
# writes it, by its name, never imported from the product.
FACTORY = "user.octo-feather.factory"


def ours(s: Scratch, cg: str) -> None:
    """The scope at cgroup CG labelled with S's factory dir, as herdr-spawn labels the scopes it
    makes (octo-feather-scratch --help, Memory admission): only this world's reckoning counts it,
    never the box's (#1707)."""
    mine = os.path.realpath(s.env["OCTO_FEATHER_SCRATCH"]).encode()
    os.setxattr(f"/sys/fs/cgroup{cg}", FACTORY, mine)


# A command's own scope labelled as ours does, from inside it (its cgroup, /proc/self/cgroup), then
# the command exec'd in its place, its pid kept.
LABEL = (
    "import os, sys; cg = open('/proc/self/cgroup').read().split('0::', 1)[1].strip();"
    " f = os.path.realpath(os.environ['OCTO_FEATHER_SCRATCH']).encode();"
    f" os.setxattr(f'/sys/fs/cgroup{{cg}}', '{FACTORY}', f);"
    " os.execvp(sys.argv[1], sys.argv[1:])"
)


def labelled(*cmd: str) -> list[str]:
    """CMD, run as a scope's own command (systemd-run --scope execs it there), labelling that
    scope with its world's factory dir first (ours, LABEL), its pid unchanged."""
    return [sys.executable, "-c", LABEL, *cmd]


def stop(*cgroups: str) -> None:
    """The scopes at CGROUPS stopped, any still there."""
    for cg in cgroups:
        if cg.endswith(".scope"):
            subprocess.run(
                ["systemctl", "--user", "stop", cg.rsplit("/", 1)[1]],  # noqa: S607
                check=False,
                capture_output=True,
            )


def alive(pid: int) -> bool:
    """PID runs (a zombie, ended but unreaped, does not)."""
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def gone(pid: int) -> bool:
    for _ in range(100):
        if not alive(pid):
            return True
        time.sleep(0.05)
    return False


def active(unit: str) -> bool:
    """UNIT is active under the user's manager."""
    is_active = ["systemctl", "--user", "is-active", "-q", unit]
    return subprocess.run(is_active, check=False).returncode == 0


@contextmanager
def probe(
    s: Scratch, prefix: str = "octo-feather-agent-probe-", env: Mapping[str, str] | None = None
) -> Generator[tuple[str, int, int]]:
    """A scope PREFIX<hex>.scope (no agent's unit) holding a pane's shell and a detached job, as
    an agent's scope holds its shell and Pi: its unit, the shell's pid (systemd-run execs it) and
    the job's. The job keeps the scope active once the closed tab's shell is hung up. Stopped on
    leaving, pass or fail, readiness included."""
    unit = f"{prefix}{secrets.token_hex(4)}.scope"
    job_file = s.root / f"job-{unit}"
    detach = '(setsid sleep 300 </dev/null >/dev/null 2>&1 & echo $! >"$0"); exec sleep 300'
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    shell = subprocess.Popen([*run, "sh", "-c", detach, str(job_file)], env=env)
    try:
        job = read_pid(job_file)
        assert scope_of(job) == scope_of(shell.pid), (scope_of(job), scope_of(shell.pid))
        assert scope_of(job).endswith(f"/{unit}"), scope_of(job)
        ours(s, scope_of(job))
        yield unit, shell.pid, job
    finally:
        shell.kill()
        stop(f"/{unit}")


def spawn_scoped(s: Scratch) -> None:
    """herdr-spawn adopts the pane's shell into its own user scope before Pi starts."""
    d = world(s, {})
    s.identity()
    wt = s.root / "wt"
    wt.mkdir()
    spawn = [str(ASSETS / "herdr-spawn"), "--workspace", "w1", "--name", "implementer-gh1"]
    ran = s.run([*spawn, "--role", "implementer", "--cwd", str(wt)])
    got = dict(x.split("=", 1) for x in ran.out.split())
    shell = int(json.loads((d / "agents.json").read_text())[got["pane"]]["shell_pid"])
    cg = scope_of(shell)
    try:
        assert f"/octo-feather-agent-{got['pane']}-" in cg, cg
        assert cg.endswith(".scope"), cg
        # its role and name on its scope, as the memory admission reckons and names it (#1621)
        held = need(s, "need", "--role", "implementer")
        show(f"need --role implementer:\n{held}")
        assert f"  agent {got['pane']} implementer-gh1 (implementer)" in held, held
        log = (d / "log").read_text().splitlines()
        assert log.index(f"pane process-info --pane {got['pane']}") < next(
            i for i, x in enumerate(log) if x.startswith("agent start ")
        ), log
        show(f"herdr-spawn: pane {got['pane']} shell {shell} in {cg}")
    finally:
        stop(cg)


# The director's ruling on #1557 (issuecomment-7470792488): each class's oom_score_adj, all above
# the user services (200) and the user manager (100).
CLASS_ADJ = {"implementer": 700, "supervisor": 500, "director": 300, "shaper": 300}


def manager_adj() -> tuple[int, int]:
    """The user manager's pid and oom_score_adj, read from /proc (its own init.scope)."""
    uid = os.getuid()
    init = f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service/init.scope"
    pid = int(Path(init, "cgroup.procs").read_text().split()[0])
    return pid, int(Path(f"/proc/{pid}/oom_score_adj").read_text())


def spawn(s: Scratch, d: Path, role: str, name: str) -> tuple[str, int, str]:
    """herdr-spawn ROLE as NAME in S's world D: its pane, shell pid and scope."""
    wt = s.root / f"wt-{name}"
    wt.mkdir()
    spawn = [str(ASSETS / "herdr-spawn"), "--workspace", "w1", "--name", name]
    got = dict(
        x.split("=", 1) for x in s.run([*spawn, "--role", role, "--cwd", str(wt)]).out.split()
    )
    shell = int(json.loads((d / "agents.json").read_text())[got["pane"]]["shell_pid"])
    return got["pane"], shell, scope_of(shell)


def procs(cg: str) -> list[int]:
    return [int(x) for x in Path(f"/sys/fs/cgroup{cg}/cgroup.procs").read_text().split()]


def spawn_preferred(s: Scratch) -> None:
    """The demo: each spawned role's scope members, the pane's shell and what it starts after,
    carry its class's oom_score_adj, above the user manager's; the scope's OOMPolicy continue."""
    d = world(s, {})
    s.identity()
    _, manager = manager_adj()
    show(f"user manager oom_score_adj {manager}")
    made: list[str] = []
    try:
        for role, want in CLASS_ADJ.items():
            pane, shell, cg = spawn(s, d, role, f"{role}-gh1")
            made.append(cg)
            assert f"/octo-feather-agent-{pane}-" in cg, cg
            (d / f"run-{pane}").write_text("exec sleep 60\n")  # a command typed after the spawn
            for _ in range(60):  # the shell's next child, started after the spawn
                if set(procs(cg)) - {shell}:
                    break
                time.sleep(0.05)
            got = {p: int(Path(f"/proc/{p}/oom_score_adj").read_text()) for p in procs(cg)}
            assert len(got) > 1, f"no child of {shell} in {cg}: {got}"
            assert set(got.values()) == {want}, (role, got)
            assert want > manager, (want, manager)
            unit = cg.rsplit("/", 1)[1]
            shown = ["systemctl", "--user", "show", unit, "-p", "OOMPolicy", "-p", "MemoryMax"]
            props = subprocess.run(shown, capture_output=True, text=True, check=True).stdout
            assert "OOMPolicy=continue" in props.split(), props
            show(f"{role} {unit}: members {got}; {' '.join(props.split())}")
    finally:
        stop(*made)


# A child allocating 16 MiB at a time, each written; at most 256 MiB.
HOG = "b = [b'\\1' * (16 << 20) for _ in range(16)]; print('lived')"


def oom_one_child(s: Scratch) -> None:
    """A child of an agent's pane past a small MemoryMax on its live scope is killed by the kernel
    there, alone: that agent's Pi (its pane's shell, standing in) and scope, a sibling agent's
    scope and the user manager live on. Bounded: a 64 MiB limit, no swap, the child stopping at
    256 MiB."""
    d = world(s, {})
    s.identity()
    manager, _ = manager_adj()
    made: list[str] = []
    try:
        pane, shell, cg = spawn(s, d, "implementer", "implementer-gh1")
        made.append(cg)
        _, peer_shell, peer = spawn(s, d, "implementer", "implementer-gh2")
        made.append(peer)
        unit, peer_unit = cg.rsplit("/", 1)[1], peer.rsplit("/", 1)[1]
        limit = ["systemctl", "--user", "set-property", "--runtime", unit]
        subprocess.run([*limit, "MemoryMax=64M", "MemorySwapMax=0"], check=True)
        # The child started in the agent's pane, as Pi starts a gate there: the shell's child.
        hog_pid, said = s.root / "hog", s.root / "hog.out"
        run = f'echo $$ >"{hog_pid}"; exec "{sys.executable}" -c "{HOG}" >"{said}" 2>&1'
        (d / f"run-{pane}").write_text(run + "\n")
        hog = read_pid(hog_pid)
        assert gone(hog), f"the child {hog} still runs"
        assert active(unit), f"{unit} ended with its child"
        events = Path(f"/sys/fs/cgroup{cg}/memory.events").read_text().split()
        oom_kills = int(events[events.index("oom_kill") + 1])
        out = said.read_text() if said.is_file() else ""
        show(f"child {hog} of {unit} past MemoryMax=64M: ended, oom_kill {oom_kills}, said {out!r}")
        assert oom_kills == 1, events
        assert "lived" not in out, out
        time.sleep(0.5)  # what the manager does on the kill, done by now
        assert alive(shell), "the agent's Pi (its pane's shell) was killed"
        assert active(unit), f"{unit} ended"
        assert alive(peer_shell), "the sibling agent was killed"
        assert active(peer_unit), f"{peer_unit} ended"
        assert alive(manager), "the user manager was killed"
        assert manager_adj()[0] == manager, "the user manager restarted"
        show(
            f"after: {unit} active, its shell {shell} alive; {peer_unit} active; manager {manager}"
        )
    finally:
        stop(*made)


def spawn_no_manager(s: Scratch) -> None:
    """No reachable user manager: exit 69 naming the need and busctl's failure, tab closed."""
    d = world(s, {})
    s.identity()
    wt = s.root / "wt"
    wt.mkdir()
    s.env.pop("DBUS_SESSION_BUS_ADDRESS", None)
    s.env["XDG_RUNTIME_DIR"] = str(s.root / "no-runtime")
    spawn = [str(ASSETS / "herdr-spawn"), "--workspace", "w1", "--name", "implementer-gh1"]
    err = s.run([*spawn, "--role", "implementer", "--cwd", str(wt)], want=69).err
    for named in ("systemd user manager", "loginctl enable-linger", "busctl: "):
        assert named in err, err
    log = (d / "log").read_text().splitlines()
    assert "tab close w1:t1" in log, log
    assert not any(x.startswith("agent start ") for x in log), log
    assert json.loads((d / "agents.json").read_text()) == {}
    show(f"herdr-spawn with no user manager: exit 69: {err.splitlines()[-1]}")


def close_owned(s: Scratch) -> None:
    """The demo: `herdr-close w1:t1` over an owned pane whose Pi exited ends its detached job;
    a foreign process tagged with w1:t1 survives."""
    unit = f"octo-feather-agent-w1:p1-{secrets.token_hex(4)}.scope"  # as adopt names it
    # The pane's shell in its scope; it detached a job (its own session, reparented), and its Pi
    # already exited. systemd-run execs the shell, so its pid is the shell's.
    job_file = s.root / "job"
    detach = '(setsid sleep 300 </dev/null >/dev/null 2>&1 & echo $! >"$0"); exec sleep 300'
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    tag = {"HERDR_TAB_ID": "w1:t1", "HERDR_WORKSPACE_ID": "w1", "HERDR_PANE_ID": "w1:p1"}
    foreign = subprocess.Popen(["sleep", "300"], env=s.env | tag, start_new_session=True)  # noqa: S607
    shell = subprocess.Popen([*run, "sh", "-c", detach, str(job_file)])
    cg = ""
    try:
        for _ in range(100):
            if job_file.is_file() and job_file.read_text().strip():
                break
            time.sleep(0.05)
        job = int(job_file.read_text())
        cg = scope_of(shell.pid)
        assert cg.endswith(f"/{unit}"), cg
        ours(s, cg)
        assert scope_of(job) == cg, (scope_of(job), cg)
        pane = {"name": "", "pane_id": "w1:p1", "workspace_id": "w1", "tab_id": "w1:t1"}
        world(s, {"w1:p1": pane | {"agent_status": "none", "shell_pid": shell.pid}})
        ran = s.run([str(ASSETS / "herdr-close"), "w1:t1"])
        out = ran.out
        show(f"herdr-close w1:t1: {out}; {ran.err}")
        head, killed = out.rsplit(" killed=", 1)
        killed, peak = killed.split(" memory_peak=w1:p1=")
        assert head == "tab=w1:t1 tab_close_rc=0", out
        assert killed.isdigit(), out
        assert int(killed) >= 1, out
        assert int(peak) > 0, out
        assert "herdr-close: w1:p1's memory peak not recorded: " in ran.err, ran.err
        assert not peak_lines(s), peak_lines(s)
        assert gone(job), f"the agent's detached job {job} still runs"
        assert alive(foreign.pid), "the foreign tagged process was ended"
    finally:
        foreign.kill()
        shell.kill()
        stop(cg or f"/{unit}")


def close_unowned(s: Scratch) -> None:
    """An unowned pane (its shell in no agent scope): closed, nothing swept, named unowned=."""
    tag = {"HERDR_TAB_ID": "w1:t1", "HERDR_WORKSPACE_ID": "w1", "HERDR_PANE_ID": "w1:p1"}
    with probe(s, "octo-feather-test-", s.env | tag) as (unit, shell, job):
        pane = {"name": "", "pane_id": "w1:p1", "workspace_id": "w1", "tab_id": "w1:t1"}
        d = world(s, {"w1:p1": pane | {"agent_status": "none", "shell_pid": shell}})
        out = s.run([str(ASSETS / "herdr-close"), "w1:t1"]).out
        assert out == "tab=w1:t1 tab_close_rc=0 killed=0 unowned=w1:p1", out
        assert "tab close w1:t1" in (d / "log").read_text().splitlines()
        assert not peak_lines(s), peak_lines(s)
        assert active(unit), f"{unit} was stopped"
        assert alive(job), "close swept a job beside an unowned pane"
        show(f"herdr-close w1:t1 over an unowned pane: {out}")


def close_foreign(s: Scratch) -> None:
    """`herdr-close w1:t1` over a pane whose shell sits in a probe scope (not w1:p1's own): the
    probe still runs, the pane named unowned= (#1070: an agent running the kit's tests)."""
    with probe(s) as (unit, shell, job):
        pane = {"name": "", "pane_id": "w1:p1", "workspace_id": "w1", "tab_id": "w1:t1"}
        world(s, {"w1:p1": pane | {"agent_status": "none", "shell_pid": shell}})
        out = s.run([str(ASSETS / "herdr-close"), "w1:t1"]).out
        show(f"herdr-close w1:t1 over a pane in {unit}: {out}")
        assert out == "tab=w1:t1 tab_close_rc=0 killed=0 unowned=w1:p1", out
        assert active(unit), f"{unit} was stopped"
        assert alive(job), "close ended a job in a scope not the pane's own"


PI = ["python3", "-c", "import time; time.sleep(300)"]  # a stand-in Pi: argv as herdr-spawn's
PANE = {"name": "implementer-gh1", "pane_id": "w1:p1", "workspace_id": "w1", "tab_id": "w1:t1"}
PANE["label"] = "gh1"
PEER = {"name": "gh1", "pane_id": "w1:p9", "workspace_id": "w1", "tab_id": "w1:t9"}
TAB_ENV = {"OCTO_FEATHER_ROLE": "implementer", "OCTO_FEATHER_PARENT": "w1:p9"}
PEER_ENV = {"HERDR_PANE_ID": "w1:p9"}  # the caller: lane gh1's supervisor


def read_pid(f: Path) -> int:
    for _ in range(100):
        if f.is_file() and f.read_text().strip():
            return int(f.read_text())
        time.sleep(0.05)
    msg = f"no pid in {f}"
    raise AssertionError(msg)


def foreign(s: Scratch) -> subprocess.Popen[bytes]:
    """A process outside any scope tagged as pane w1:p1's agent, with its own session."""
    tag = {"HERDR_TAB_ID": "w1:t1", "HERDR_WORKSPACE_ID": "w1", "HERDR_PANE_ID": "w1:p1"}
    tag |= {"OCTO_FEATHER_SESSION_ID": "foreign", "OCTO_FEATHER_ROLE": "foreign"}
    return subprocess.Popen(["sleep", "300"], env=s.env | tag, start_new_session=True)  # noqa: S607


def park(s: Scratch, want: int = 0) -> tuple[str, str]:
    """`herdr-close --park w1:p1` from its supervisor w1:p9, lane gh1's in S's state: the parked
    line it appended to the lane log ('' for none), and stderr."""
    lanes = s.home / ".local" / "state" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True, exist_ok=True)
    (lanes / "gh1.toml").write_text('issue = "1"\nsupervisor = "w1:p9"\n')
    log = lanes / "gh1.handoffs.jsonl"
    before = log.read_text() if log.is_file() else ""
    ran = s.run([str(ASSETS / "herdr-close"), "--park", "w1:p1"], env=PEER_ENV, want=want)
    assert not ran.out, ran.out
    after = log.read_text() if log.is_file() else ""
    return after.removeprefix(before).strip(), ran.err


def parked_ok(line: str, wt: Path) -> dict[str, str]:
    got = cast("dict[str, str]", json.loads(line))
    want = {"kind": "parked", "pane": "w1:p1", "name": "implementer-gh1", "role": "implementer"}
    want |= {"parent": "w1:p9", "cwd": str(wt.resolve()), "session": "S1", "label": "gh1"}
    assert {k: got.get(k) for k in want} == want, got
    return got


def park_owned(s: Scratch) -> None:
    """The demo: `herdr-close --park w1:p1` over an owned idle agent with a background job in
    its scope, then again once the job ended, then herdr-say to its name."""
    unit = f"octo-feather-agent-w1:p1-{secrets.token_hex(4)}.scope"  # as adopt names it
    wt = s.root / "wt"
    wt.mkdir()
    pi_file, job_file = s.root / "pi", s.root / "job"
    # The pane's shell in its scope, its Pi started in WT under the tab's env, and a detached job.
    script = 'cd "$0"; p=$1 j=$2; shift 2; "$@" & echo $! >"$p"'
    script += '; (setsid sleep 300 </dev/null >/dev/null 2>&1 & echo $! >"$j"); exec sleep 300'
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    args = [*run, "sh", "-c", script, str(wt), str(pi_file), str(job_file)]
    other = foreign(s)
    shell = subprocess.Popen([*args, *PI, "--session-id", "S1"], env=env)
    cg = ""
    resumed = ""
    try:
        pi, job = read_pid(pi_file), read_pid(job_file)
        cg = scope_of(shell.pid)
        assert cg.endswith(f"/{unit}"), cg
        ours(s, cg)
        assert scope_of(job) == cg, (scope_of(job), cg)
        agents = {"w1:p1": PANE | {"agent_status": "idle", "shell_pid": shell.pid, "pi_pid": pi}}
        d = world(s, agents | {"w1:p9": PEER | {"agent_status": "idle"}})
        out, err = park(s, 75)
        show(f"herdr-close --park w1:p1 with a background job: exit 75: {err.strip()}")
        assert not out, out
        assert [x for x in err.splitlines() if x.startswith("  ")] == [f"  {job} sleep 300"], err
        assert not any("close" in x for x in (d / "log").read_text().splitlines()), "closed"
        assert alive(job), "the refused park ended the job"
        os.kill(job, 9)
        assert gone(job), job
        out, err = park(s)
        show(f"herdr-close --park w1:p1 once the job ended: {out}")
        show(f"close report: {err.strip()}")
        line = parked_ok(out, wt)
        assert "tab close w1:t1" in (d / "log").read_text().splitlines()
        assert err.startswith("tab=w1:t1 tab_close_rc=0 killed="), err
        parked_peak(s, err, unit)
        assert gone(pi), "Pi still runs"
        assert gone(shell.pid), "its scope still runs"
        assert alive(other.pid), "the foreign tagged process was ended"
        resumed = resume(s, d, line)
    finally:
        other.kill()
        shell.kill()
        stop(cg or f"/{unit}")
        if resumed:
            g = json.loads((s.root / "herdr" / "agents.json").read_text())[resumed]
            stop(scope_of(int(g["shell_pid"])))


def parked_peak(s: Scratch, err: str, unit: str) -> None:
    """Park's report ERR names w1:p1's memory peak, and the peaks file's last line records it,
    its scope UNIT, ended park."""
    peak = int(err.split(" memory_peak=w1:p1=", 1)[1].split(maxsplit=1)[0])
    want = {"role": "implementer", "class": "worker", "pane": "w1:p1", "session": "S1"}
    want |= {"scope": unit, "memory_peak": peak, "ended": "park"}
    last = peak_lines(s)[-1]
    assert {k: last.get(k) for k in want} == want, last


def resume(s: Scratch, d: Path, line: dict[str, str]) -> str:
    """LINE in the lane log, where park appended it: herdr-say --parked finds it, and herdr-say to
    its name resumes it with its session; its pane."""
    s.identity()
    found = s.run([str(ASSETS / "herdr-say"), "--parked", "implementer-gh1"]).out
    assert json.loads(found) == line | {"lane": "gh1"}, found
    said = s.run([str(ASSETS / "herdr-say"), "implementer-gh1", "go on"]).out
    resumed = said.removeprefix("pane=").split()[0]
    g = json.loads((d / "agents.json").read_text())[resumed]
    assert g["env"]["OCTO_FEATHER_SESSION_ID"] == "S1", g
    prompts = (d / "prompts").read_text().splitlines()
    assert prompts == [f"{resumed}\tResumed from park as pane={resumed}. go on"], prompts
    show(f"herdr-say implementer-gh1 go on: {said} (session S1)")
    return resumed


def park_unowned(s: Scratch) -> None:
    """`herdr-close --park w1:p1` over an unowned pane, a job and a foreign process beside it."""
    wt = s.root / "wt"
    wt.mkdir()
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    with probe(s, "octo-feather-test-") as (unit, shell, held):
        pi = subprocess.Popen([*PI, "--session-id", "S1"], cwd=wt, env=env, start_new_session=True)
        job = subprocess.Popen(["sleep", "300"], env=env, start_new_session=True)  # noqa: S607
        other = foreign(s)
        try:
            agent = PANE | {"agent_status": "done", "shell_pid": shell, "pi_pid": pi.pid}
            world(s, {"w1:p1": agent} | {"w1:p9": PEER | {"agent_status": "idle"}})
            out, err = park(s)
            parked_ok(out, wt)
            assert err.strip() == "tab=w1:t1 tab_close_rc=0 killed=0 unowned=w1:p1", err
            assert alive(job.pid), "park swept a job beside an unowned pane"
            assert alive(held), "park swept a job in the shell's scope"
            assert active(unit), f"{unit} was stopped"
            assert alive(other.pid), "the foreign tagged process was ended"
            show(f"herdr-close --park w1:p1 unowned: {out}; {err.strip()}")
        finally:
            for p in (pi, job, other):
                p.kill()


def park_foreign(s: Scratch) -> None:
    """`herdr-close --park w1:p1` over an idle agent whose shell sits, with a job, in a probe
    scope (not w1:p1's own): parked, not refused for the job, the pane unowned=, the probe and
    its job still run."""
    wt = s.root / "wt"
    wt.mkdir()
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    with probe(s) as (unit, shell, job):
        pi = subprocess.Popen([*PI, "--session-id", "S1"], cwd=wt, env=env, start_new_session=True)
        try:
            agent = PANE | {"agent_status": "idle", "shell_pid": shell, "pi_pid": pi.pid}
            world(s, {"w1:p1": agent} | {"w1:p9": PEER | {"agent_status": "idle"}})
            out, err = park(s)
            show(f"herdr-close --park w1:p1 in {unit}: {out}; {err.strip()}")
            parked_ok(out, wt)
            assert err.strip() == "tab=w1:t1 tab_close_rc=0 killed=0 unowned=w1:p1", err
            assert active(unit), f"{unit} was stopped"
            assert alive(job), "park ended a job in a scope not the pane's own"
        finally:
            pi.kill()


def rewritten(cwd: Path, env: Mapping[str, str]) -> subprocess.Popen[bytes]:
    """A stand-in Pi whose argv is `pi` only, as Pi 1.3.0 rewrites its title (#1543): cat with
    argv `pi`, returned once it echoed a line (its exec done, so its /proc cmdline is `pi`)."""
    pipe = subprocess.PIPE
    cat = subprocess.Popen(
        ["pi"],  # noqa: S607
        executable="cat",
        cwd=cwd,
        env=env,
        stdin=pipe,
        stdout=pipe,
        start_new_session=True,
    )
    assert cat.stdin
    assert cat.stdout
    cat.stdin.write(b"up\n")
    cat.stdin.flush()
    assert cat.stdout.readline() == b"up\n"
    assert Path(f"/proc/{cat.pid}/cmdline").read_bytes() == b"pi\0"
    return cat


def park_rewritten(s: Scratch) -> None:
    """`herdr-close --park w1:p1` over an idle agent whose Pi rewrote its argv to `pi`: parked,
    the session from that Pi's own environment, never the foreign process tagged w1:p1's."""
    wt = s.root / "wt"
    wt.mkdir()
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    with probe(s, "octo-feather-test-") as (_, shell, _):
        pi, other = rewritten(wt, env), foreign(s)
        try:
            agent = PANE | {"agent_status": "idle", "shell_pid": shell, "pi_pid": pi.pid}
            world(s, {"w1:p1": agent} | {"w1:p9": PEER | {"agent_status": "idle"}})
            out, err = park(s)
            show(f"herdr-close --park w1:p1 (argv: pi): {out}; {err.strip()}")
            parked_ok(out, wt)
            assert alive(other.pid), "the foreign tagged process was ended"
        finally:
            for p in (pi, other):
                p.kill()


def park_refused(s: Scratch) -> None:
    """`herdr-close --park w1:p1` over a working agent, a Pi without --session-id, and a Pi
    with argv `pi` and no session in its own environment (a foreign process tagged w1:p1 holds
    one): each refusal names what it looked for, what it found and the fix."""
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    pi = subprocess.Popen([*PI, "--session-id", "S1"], env=env, start_new_session=True)
    bare = subprocess.Popen(PI, env=s.env | TAB_ENV, start_new_session=True)
    plain, other = rewritten(s.root, s.env | TAB_ENV), foreign(s)
    found = {"idle": f"argv: {' '.join(PI)}", "rewritten": "argv: pi"}
    try:
        for status, proc, want, how in (
            ("working", pi, 75, "S1"),
            ("idle", bare, 65, "none"),
            ("rewritten", plain, 65, "none"),
        ):
            agent = PANE | {"agent_status": status.replace("rewritten", "idle"), "pi_pid": proc.pid}
            (s.root / status).mkdir()
            d = world(sub := Scratch(s.root / status), {"w1:p1": agent})
            err = sub.run([str(ASSETS / "herdr-close"), "--park", "w1:p1"], want=want).err
            assert not any("close" in x for x in (d / "log").read_text().splitlines()), err
            if want == 65:  # no herdr-spawn session
                for named in ("looked for ", f"found pid {proc.pid} {found[status]}", "Fix: "):
                    assert named in err, err
                assert "foreign" not in err, err
            show(f"herdr-close --park w1:p1 ({status}, session {how}): exit {want}: {err.strip()}")
    finally:
        for p in (pi, bare, plain, other):
            p.kill()


def park_malformed(s: Scratch) -> None:
    """`herdr-close --park w1:p1` with Herdr's foreground cwd false, then argv 0 (malformed,
    falsey, not null)."""
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    pi = subprocess.Popen([*PI, "--session-id", "S1"], env=env, start_new_session=True)
    try:
        for field, bad in (("cwd", "false"), ("argv", "0")):
            (s.root / field).mkdir()
            sub = Scratch(s.root / field)
            agent = PANE | {"agent_status": "idle", "pi_pid": pi.pid}
            d = world(sub, {"w1:p1": agent})
            fake = (sub.bin / "herdr").resolve()
            (sub.bin / "herdr").unlink()
            patch = f".result.process_info.foreground_processes[0].{field} = {bad}"
            wrap = f'if [ "$1 $2" = "pane process-info" ]; then "{fake}" "$@" | jq -c \'{patch}\''
            wrap += f'; else exec "{fake}" "$@"; fi\n'
            (sub.bin / "herdr").write_text("#!/bin/sh\n" + wrap)
            (sub.bin / "herdr").chmod(0o755)
            ran = sub.run([str(ASSETS / "herdr-close"), "--park", "w1:p1"], want=76)
            assert f"].{field}: not " in ran.err, ran.err
            assert not ran.out, ran.out
            assert not any("close" in x for x in (d / "log").read_text().splitlines()), ran.err
            show(f"herdr-close --park w1:p1 ({field} {bad}): exit 76: {ran.err.strip()}")
    finally:
        pi.kill()


def close_peak(s: Scratch) -> None:
    """The demo: `herdr-close TAB` of a spawned implementer, its Pi holding 64 MiB."""
    d = world(s, {})
    s.identity()
    pane, _, cg = spawn(s, d, "implementer", "implementer-gh1")
    try:
        pi_in(s, d, pane)
        g = json.loads((d / "agents.json").read_text())[pane]
        out = s.run([str(ASSETS / "herdr-close"), g["tab_id"]]).out
        show(f"herdr-close {g['tab_id']}: {out}")
        fields = dict(x.split("=", 1) for x in out.split())
        assert fields["tab_close_rc"] == "0", out
        shown, peak = fields["memory_peak"].rsplit("=", 1)
        assert shown == pane, out
        assert int(peak) >= 64 * MIB, out
        last = peak_lines(s)[-1]
        show(f"peaks file's last line: {json.dumps(last)}")
        want = {"role": "implementer", "class": "worker", "pane": pane}
        want |= {"session": g["env"]["OCTO_FEATHER_SESSION_ID"], "scope": cg.rsplit("/", 1)[1]}
        want |= {"memory_peak": int(peak), "ended": "close"}
        assert {k: last.get(k) for k in want} == want, last
        assert isinstance(last["at"], str), last
    finally:
        stop(cg)


def need_line(s: Scratch, kind: str) -> str:
    """`octo-feather-scratch need KIND`'s need line, its exit 0 or 75 (a start not admitted now on
    the box's memory: its --help, Memory admission)."""
    return next(x for x in need(s, "need", kind).splitlines() if x.startswith("need: "))


def need(s: Scratch, *args: str) -> str:
    """`octo-feather-scratch ARGS`'s stdout, its exit 0 or 75 (as need_line)."""
    p = subprocess.run([SCRATCH, *args], env=s.env, capture_output=True, text=True, check=False)
    assert p.returncode in (0, 75), f"{args}: exit {p.returncode}\n{p.stdout}{p.stderr}"
    return p.stdout


def close_space_peaks(s: Scratch) -> None:
    """`herdr-close w1` over a spawned implementer and supervisor records each; a worker run's
    need is unchanged by their lines."""
    d = world(s, {})
    s.identity()
    made: list[str] = []
    try:
        panes: dict[str, str] = {}
        for role in ("implementer", "supervisor"):
            pane, _, cg = spawn(s, d, role, f"{role}-gh1")
            made.append(cg)
            panes[pane] = role
            pi_in(s, d, pane)
        write = ["sh", "-c", 'head -c 3000000 /dev/zero > "$TMPDIR/f"']
        s.run([SCRATCH, "run", "worker", "--", *write])
        before = need_line(s, "worker")
        out = s.run([str(ASSETS / "herdr-close"), "w1"]).out
        show(f"herdr-close w1: {out}")
        shown = dict(x.rsplit("=", 1) for x in out.split(" memory_peak=", 1)[1].split(","))
        lines = peak_lines(s)[-2:]
        show("".join(f"peaks line: {json.dumps(x)}\n" for x in lines).rstrip())
        got = {str(x["pane"]): (x["role"], x["class"], x["ended"], x["memory_peak"]) for x in lines}
        classes = {"implementer": "worker", "supervisor": "supervisor"}
        want = {p: (r, classes[r], "close", int(shown[p])) for p, r in panes.items()}
        assert got == want, (got, want)
        assert all(int(v) >= 64 * MIB for v in shown.values()), out
        after = need_line(s, "worker")
        show(f"need worker, before and after: {before}")
        assert after == before, (before, after)
    finally:
        stop(*made)


def close_unreadable(s: Scratch) -> None:
    """`herdr-close w1:t1` over an owned pane, its Pi a herdr-spawn session, whose scope has no
    memory.peak: closed, named, nothing recorded."""
    tag = secrets.token_hex(4)
    unit, part = f"octo-feather-agent-w1:p1-{tag}.scope", f"octofeathertest{tag}.slice"
    # The slice's name holds no dash: each would nest it in a parent slice its stop leaves behind.
    pi_file = s.root / "pi"
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    run += ["--slice", part, "-p", "MemoryAccounting=no"]
    script = '"$@" & echo $! >"$0"; exec sleep 300'
    world(s, {})
    env = s.env | TAB_ENV | {"OCTO_FEATHER_SESSION_ID": "S1"}
    shell = subprocess.Popen(
        [*run, "sh", "-c", script, str(pi_file), *PI, "--session-id", "S1"], env=env
    )
    try:
        pi = read_pid(pi_file)
        cg = scope_of(shell.pid)
        assert cg.endswith(f"/{unit}"), cg
        ours(s, cg)
        if Path(f"/sys/fs/cgroup{cg}/memory.peak").exists():  # the premise unmet: skipped (77)
            show(f"skipped: this user manager gives {cg} the memory controller anyway")
            sys.exit(77)
        world(s, {"w1:p1": PANE | {"agent_status": "idle", "shell_pid": shell.pid, "pi_pid": pi}})
        ran = s.run([str(ASSETS / "herdr-close"), "w1:t1"])
        show(f"herdr-close w1:t1, no memory.peak: {ran.out}; {ran.err}")
        assert ran.out.startswith("tab=w1:t1 tab_close_rc=0 killed="), ran.out
        assert ran.out.endswith(" memory_peak=w1:p1=unreadable"), ran.out
        assert "herdr-close: w1:p1's memory peak not recorded: " in ran.err, ran.err
        assert "memory.peak unreadable" in ran.err, ran.err
        assert not peak_lines(s), peak_lines(s)
    finally:
        shell.kill()
        stop(f"/{unit}")
        subprocess.run(["systemctl", "--user", "stop", part], check=False, capture_output=True)  # noqa: S607


PEAK = (close_peak, close_space_peaks, close_unreadable)
PARK = (park_owned, park_unowned, park_foreign, park_rewritten, park_refused, park_malformed)

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(
        spawn_scoped,
        spawn_preferred,
        oom_one_child,
        spawn_no_manager,
        close_owned,
        close_unowned,
        close_foreign,
        *PEAK,
        *PARK,
    )
