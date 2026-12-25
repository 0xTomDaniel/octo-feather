#!/usr/bin/env python3
"""herdr_scope.py adopt PANE ROLE NAME | close TAB|SPACE | park PANE: an agent's own systemd user
scope (#1000), and parking it (#1001).

The rule (the scoped launch, owned teardown, unowned panes, the no-manager refusal and the
macOS limit; park's metadata and refusals): herdr-comms SKILL.md, Spawn an agent, Close an agent
or a lane space, and Park an idle agent.

adopt PANE ROLE NAME (herdr-spawn's step, before agent start): PANE's shell adopted into a new scope
octo-feather-agent-PANE-<hex>.scope, waited until active, with ROLE's out-of-memory preference
(#1557: its oom_score_adj on every member, the scope's OOMPolicy=continue; what each means:
herdr-comms SKILL.md, Spawn an agent), and ROLE, the agent's NAME and its start time written on its
cgroup (ROLE_ATTR, NAME_ATTR, STARTED_ATTR; COVER too, spawned in a run's tree), where
octo-feather-scratch reads them for its memory reservations and holders (its --help, Memory
admission; #1621, #1707). Exit 0 scoped, or unscoped on macOS;
69 the Linux refusal, busctl's own error, the preference or the labels not set, and the need on
stderr; 76 Herdr's answer malformed; Herdr's own exit when it fails. Closing the tab is the
caller's.

close TAB|SPACE (herdr-close's plain close): prints `tab=|space=ID ..._close_rc=RC killed=N
[memory_peak=PANE=BYTES|unreadable,...] [unowned=PANE,...]` and exits RC, Herdr's close status;
closed, each herdr-spawn agent's Herdr extension dir goes (herdr-pi/SESSION in the state dir), and
its scratch root, its TMPDIR
(`octo-feather-scratch close SESSION`; park keeps it: `octo-feather-scratch park SESSION`). A Herdr
answer that fails or breaks the shape below stops it before anything is closed: Herdr's exit, or 76
for a malformed one. Before the close it reads each closed pane's agent (its name from `herdr agent
get`, its role and session from its Pi process, as park reads them); once Herdr's close succeeded,
it hands them to `octo-feather-handoff close --caller HERDR_PANE_ID`, and names on stderr a caller
owning no log (the rule: herdr-comms SKILL.md, Close an agent or a lane space).
memory_peak= (#1605): each owned pane's agent scope's cgroup v2 memory.peak, read before Herdr's
close (a scope emptied by it is collected, its cgroup gone), the most memory the agent (Pi and its
tools; its runs have scopes of their own) held at once. Each is appended to the scratch peaks file
as one agent line, ended close or park (`octo-feather-scratch agent-peak`; the file and the line:
its --help, Space), the agent's role and session as park reads them, its class the oom_score_adj
table's (oom_adj). None is recorded, the pane and why named on stderr, for a memory.peak unreadable
(a kernel before 5.19, no memory controller: `unreadable` in the line), a pane with no herdr-spawn
Pi with a role, or a line the scratch command refused; nor for an unowned pane (unowned=).

park PANE (herdr-close --park): close's report (its memory peaks recorded ended park) on stderr,
then, the close ok, the scratch root's bound (`octo-feather-scratch park --trim SESSION`: what the
root held, dropped and keeps), nothing on stdout, and exits close's
status; it hands the parked line to `octo-feather-handoff park --caller HERDR_PANE_ID` (when:
comms spec #roles-park; which log takes it: its --help), and names on stderr, with the line, a
park no log takes; what it reads and its refusals: herdr-comms SKILL.md, Park an idle agent.

Herdr's answers are checked here by hand against the shape Herdr 0.9.5 states for them
(`herdr api schema --json`, protocol 22: PaneInfo, PaneProcessInfo): every field named,
unknown ones rejected, the failing field named; of `agent get` and `tab get` (AgentInfo,
TabInfo) only the one field read is required, and the type only checked when given. Hand-written,
not jsonschema: this runs under an agent's own python3, which has no jsonschema (the kit's
scripts stay standard-library-only: AGENTS.md Rules).
"""

from __future__ import annotations

import json
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO, cast

BAD_ANSWER = 76  # EX_PROTOCOL
REFUSED = 69  # EX_UNAVAILABLE
PREFIX = "octo-feather-agent-"
# A run's own scope (octo-feather-scratch --help, Run scope), and the extended attribute on its
# cgroup naming the agent scope it is bound to (that scope's cgroup path), written as it starts.
RUN_SCOPE = re.compile(r"octo-feather-run-[a-z][a-z0-9-]*-[0-9a-f]{8}\.scope")
BOUND = "user.octo-feather.agent"
# The extended attributes on an agent scope's cgroup naming its role, its Herdr name and when it
# started (seconds since the epoch), written by adopt.
ROLE_ATTR, NAME_ATTR = "user.octo-feather.role", "user.octo-feather.name"
STARTED_ATTR = "user.octo-feather.started"
# The extended attribute on a kit scope's cgroup, agent or run, naming the run scope (its cgroup
# path) whose tree started it, written as it starts (runs_above): what reserves for it
# (octo-feather-scratch --help, Memory admission; #1707).
COVER = "user.octo-feather.run"
ENVELOPE = {"id", "result"}
# Herdr 0.9.5 PaneInfo: its fields, and the required ones.
PANE_FIELDS = {
    "agent", "agent_session", "agent_status", "cwd", "display_agent", "focused", "foreground_cwd",
    "label", "pane_id", "restore_error", "revision", "scroll", "state_labels", "tab_id",
    "terminal_id", "terminal_title", "terminal_title_stripped", "title", "tokens", "workspace_id",
}  # fmt: skip
PANE_REQUIRED = {
    "pane_id", "terminal_id", "workspace_id", "tab_id", "focused", "agent_status", "revision",
}  # fmt: skip
# Herdr 0.9.5 PaneProcessInfo: its fields; pane_id the only required one.
PROCESS_FIELDS = {
    "foreground_process_group_id",
    "foreground_processes",
    "pane_id",
    "shell_pid",
    "tty",
}
# Herdr 0.9.5 PaneProcessInfoProcess: its fields, and the required ones.
FG_FIELDS = {"argv", "argv0", "cmdline", "cwd", "name", "pid"}
FG_REQUIRED = {"pid", "name"}
# Herdr 0.9.5 AgentInfo and TabInfo: their fields.
AGENT_FIELDS = {
    "agent", "agent_session", "agent_status", "completion_seq", "cwd", "display_agent", "focused",
    "foreground_cwd", "interactive_ready", "launch_pending", "name", "pane_id", "revision",
    "screen_detection_skipped", "state_change_seq", "state_labels", "tab_id", "terminal_id",
    "terminal_title", "terminal_title_stripped", "title", "tokens", "workspace_id",
}  # fmt: skip
# Herdr 0.9.5 AgentInfo's required fields, checked on `agent list` (octo-feather-lane stale).
AGENT_REQUIRED = {
    "terminal_id", "agent_status", "workspace_id", "tab_id", "pane_id", "focused", "revision",
}  # fmt: skip
TAB_FIELDS = {
    "agent_status", "focused", "label", "number", "pane_count", "tab_id", "workspace_id",
}  # fmt: skip
KIT = Path(__file__).resolve().parents[4]
# A Pi session id as herdr-spawn and pi-role --record take it: one path component.
SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
NOT_NOW = 75  # EX_TEMPFAIL
NOT_SPAWNED = 65  # EX_DATAERR
# The kit's oom_score_adj table (gate-budget.toml, its comment says why each class sits where it
# does): a role named there takes its value, any other role the worker's.
OOM_TABLE = "oom_score_adj"
# systemd's DefaultOOMScoreAdjust for user services (the user manager itself runs at 100): every
# agent's value must be above it, so the kernel picks an agent first (#1557); 1000 the kernel's top.
OOM_FLOOR, OOM_TOP = 200, 1000


class BadAnswerError(Exception):
    """A Herdr answer not of the shape Herdr states for it."""


class HerdrFailedError(Exception):
    """A Herdr call that failed: its exit and output."""

    def __init__(self, rc: int, said: str) -> None:
        super().__init__(said)
        self.rc = rc


@dataclass(frozen=True)
class Pane:
    pane_id: str
    tab_id: str
    workspace_id: str
    agent_status: str


@dataclass(frozen=True)
class Process:
    """One foreground process Herdr names for a pane."""

    pid: int
    argv: tuple[str, ...]
    cwd: str


@dataclass(frozen=True)
class ProcessInfo:
    shell_pid: int | None
    foreground: tuple[Process, ...]


def herdr(*args: str) -> object:
    """`herdr ARGS`'s parsed JSON answer; HerdrFailedError when it fails."""
    p = subprocess.run(["herdr", *args], capture_output=True, text=True, check=False)  # noqa: S607
    if p.returncode != 0:
        raise HerdrFailedError(p.returncode, (p.stderr or p.stdout).strip())
    try:
        return cast("object", json.loads(p.stdout))
    except ValueError as e:
        msg = f"herdr {' '.join(args)}: not JSON ({e})"
        raise BadAnswerError(msg) from e


def record(v: object, where: str, fields: set[str], required: set[str]) -> dict[str, object]:
    """V as an object holding only FIELDS, each of REQUIRED present."""
    if not isinstance(v, dict):
        msg = f"{where}: not an object"
        raise BadAnswerError(msg)
    d = cast("dict[str, object]", v)
    unknown = sorted(set(d) - fields)
    if unknown:
        msg = f"{where}: unknown field {unknown[0]}"
        raise BadAnswerError(msg)
    missing = sorted(required - set(d))
    if missing:
        msg = f"{where}: no field {missing[0]}"
        raise BadAnswerError(msg)
    return d


def text(d: dict[str, object], key: str, where: str) -> str:
    v = d[key]
    if not isinstance(v, str) or not v:
        msg = f"{where}.{key}: not a non-empty string"
        raise BadAnswerError(msg)
    return v


def pid_of(v: object, where: str) -> int:
    if not isinstance(v, int) or isinstance(v, bool) or v <= 0:
        msg = f"{where}: not a pid"
        raise BadAnswerError(msg)
    return v


def result(answer: object, where: str, kind: str, key: str, *, typed: bool = True) -> object:
    """The answer's result[KEY], its envelope and type checked (unless not TYPED, when given)."""
    env = record(answer, where, ENVELOPE, {"result"})
    res = record(env["result"], f"{where}.result", {key, "type"}, {key, "type"} if typed else {key})
    if res.get("type", kind) != kind:
        msg = f"{where}.result.type: {res['type']!r}, not {kind!r}"
        raise BadAnswerError(msg)
    return res[key]


def panes(workspace: str) -> list[Pane]:
    """WORKSPACE's panes, from `herdr pane list --workspace`."""
    where = f"herdr pane list --workspace {workspace}"
    got = result(herdr("pane", "list", "--workspace", workspace), where, "pane_list", "panes")
    if not isinstance(got, list):
        msg = f"{where}: result.panes not a list"
        raise BadAnswerError(msg)
    out: list[Pane] = []
    for i, v in enumerate(cast("list[object]", got)):
        at = f"{where}: result.panes[{i}]"
        d = record(v, at, PANE_FIELDS, PANE_REQUIRED)
        ids = (text(d, "pane_id", at), text(d, "tab_id", at), text(d, "workspace_id", at))
        out.append(Pane(*ids, text(d, "agent_status", at)))
    return out


@dataclass(frozen=True)
class Agent:
    pane_id: str
    name: str


def agents() -> list[Agent]:
    """Every agent Herdr runs, from `herdr agent list` (AgentInfo each, name a string or null)."""
    where = "herdr agent list"
    got = result(herdr("agent", "list"), where, "agent_list", "agents", typed=False)
    if not isinstance(got, list):
        msg = f"{where}: result.agents not a list"
        raise BadAnswerError(msg)
    out: list[Agent] = []
    for i, v in enumerate(cast("list[object]", got)):
        at = f"{where}: result.agents[{i}]"
        d = record(v, at, AGENT_FIELDS, AGENT_REQUIRED)
        name = d.get("name")
        if name is not None and not isinstance(name, str):
            msg = f"{at}.name: not a string or null"
            raise BadAnswerError(msg)
        out.append(Agent(text(d, "pane_id", at), name or ""))
    return out


def shell_pid(pane: str) -> int | None:
    """PANE's shell pid from `herdr pane process-info`; None when Herdr names none."""
    return process_info(pane).shell_pid


def process_info(pane: str) -> ProcessInfo:
    """PANE's shell pid and foreground processes, from `herdr pane process-info`."""
    where = f"herdr pane process-info --pane {pane}"
    got = result(
        herdr("pane", "process-info", "--pane", pane), where, "pane_process_info", "process_info"
    )
    d = record(got, f"{where}: result.process_info", PROCESS_FIELDS, {"pane_id"})
    if d["pane_id"] != pane:
        msg = f"{where}: result.process_info.pane_id {d['pane_id']!r}, not {pane!r}"
        raise BadAnswerError(msg)
    pid = d.get("shell_pid")
    if pid is not None:
        pid = pid_of(pid, f"{where}: result.process_info.shell_pid")
    fg = d.get("foreground_processes", [])
    if not isinstance(fg, list):
        msg = f"{where}: result.process_info.foreground_processes not a list"
        raise BadAnswerError(msg)
    procs: list[Process] = []
    for i, v in enumerate(cast("list[object]", fg)):
        at = f"{where}: result.process_info.foreground_processes[{i}]"
        p = record(v, at, FG_FIELDS, FG_REQUIRED)
        # argv: array of string, or null; cwd: string or null. Only absent or null become empty.
        raw = p.get("argv")
        items = cast("list[object]", raw) if isinstance(raw, list) else None
        if raw is not None and (items is None or not all(isinstance(x, str) for x in items)):
            msg = f"{at}.argv: not a list of strings or null"
            raise BadAnswerError(msg)
        argv = cast("list[str]", items or [])
        cwd = p.get("cwd")
        if cwd is not None and not isinstance(cwd, str):
            msg = f"{at}.cwd: not a string or null"
            raise BadAnswerError(msg)
        cwd = cwd or ""
        procs.append(Process(pid_of(p["pid"], f"{at}.pid"), tuple(argv), cwd))
    return ProcessInfo(pid, tuple(procs))


def scope_of(pid: int, pane: str) -> str | None:
    """The scope PID runs in (its cgroup v2 path) when it is PANE's own, the unit adopt names for
    PANE under this user's own manager (the rule: herdr-comms SKILL.md, Close an agent or a lane
    space), else None: an unowned process, one gone, or no /proc (macOS)."""
    return agent_scope(pid, re.escape(pane))


def agent_scope(pid: int, pane: str = r"[^/]+") -> str | None:
    """The agent scope PID runs in (its cgroup v2 path): adopt's unit for a pane PANE matches (a
    regex; any pane by default) under this user's own manager, else None (as scope_of). A PID in
    a run scope (RUN_SCOPE) runs in the agent scope that run is bound to: its BOUND attribute,
    read from the cgroup itself, so no user manager is asked (a qc sandbox reaches none)."""
    try:
        lines = Path(f"/proc/{pid}/cgroup").read_text().splitlines()
    except OSError:
        return None
    path = next((x[3:] for x in lines if x.startswith("0::")), "")
    mine = f"/user@{os.getuid()}.service/"
    if mine in path and RUN_SCOPE.fullmatch(path.rsplit("/", 1)[-1]):
        try:
            path = os.getxattr(f"/sys/fs/cgroup{path}", BOUND).decode()
        except OSError:
            return None  # a run bound to no agent scope
    name = path.rsplit("/", 1)[-1]
    own = re.fullmatch(re.escape(PREFIX) + pane + r"-[0-9a-f]{8}\.scope", name)
    return path if mine in path and own else None


def runs_above(pid: int) -> list[str]:
    """The run scopes (their cgroup paths) PID and its ancestors run in, under this user's own
    manager, nearest first: the runs whose tree PID is in (octo-feather-scratch --help, Memory
    admission); [] with none, or no /proc (macOS)."""
    out: list[str] = []
    mine = f"/user@{os.getuid()}.service/"
    while pid > 1:
        try:
            lines = Path(f"/proc/{pid}/cgroup").read_text().splitlines()
            stat = Path(f"/proc/{pid}/stat").read_text()
        except OSError:
            break
        path = next((x[3:] for x in lines if x.startswith("0::")), "")
        if mine in path and RUN_SCOPE.fullmatch(path.rsplit("/", 1)[-1]) and path not in out:
            out.append(path)
        pid = int(stat.rsplit(")", 1)[1].split()[1])  # its parent (proc(5), stat field 4)
    return out


def cover(cg: str, run: str) -> str:
    """The kit scope at cgroup CG recorded as started in run RUN's tree (COVER): '' or why not."""
    try:
        os.setxattr(f"/sys/fs/cgroup{cg}", COVER, run.encode())
    except OSError as e:
        return f"{COVER} on {cg.rsplit('/', 1)[-1]}: {e}"
    return ""


def bind(run: str, agent: str) -> str:
    """The run scope at cgroup RUN recorded as bound to the agent scope at cgroup AGENT, where
    agent_scope reads it with no manager (BOUND): '' or why not."""
    try:
        os.setxattr(f"/sys/fs/cgroup{run}", BOUND, agent.encode())
    except OSError as e:
        return f"{BOUND} on {run.rsplit('/', 1)[-1]}: {e}"
    return ""


def oom_adj(role: str, *, exact: bool = False) -> tuple[int, str]:
    """ROLE's oom_score_adj from the kit's gate-budget.toml table (OOM_TABLE), and '', or 0 and
    why it has none. The whole table is checked on every read, so a bad value is refused at the
    next spawn of any role, not only its own; a table with no worker is refused, and, when EXACT
    (a class no role falls back from: run), one without ROLE."""
    values, bad = oom_table()
    if bad:
        return 0, bad
    if exact and role not in values:
        return 0, f"gate-budget.toml [{OOM_TABLE}]: no {role}"
    return values[role if role in values else "worker"], ""


def role_class(role: str) -> tuple[str, str]:
    """ROLE's class in the oom_score_adj table, the entry oom_adj takes its value from (its own,
    else worker), and '', or '' and why the table is refused."""
    values, bad = oom_table()
    return ("", bad) if bad else (role if role in values else "worker", "")


def oom_table() -> tuple[dict[str, int], str]:
    """The kit's gate-budget.toml table (OOM_TABLE), and '', or {} and why it is refused."""
    import tomllib  # noqa: PLC0415 (Linux only: macOS's python3 may predate tomllib)

    where = f"gate-budget.toml [{OOM_TABLE}]"
    try:
        d = tomllib.loads((KIT / "gate-budget.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        return {}, f"{where}: {e}"
    # Checked by hand, not a schema library: the kit's scripts stay standard-library-only
    # (module docstring; AGENTS.md Rules), and this runs under an agent's own python3.
    table = d.get(OOM_TABLE)
    if not isinstance(table, dict):
        return {}, f"{where}: no such table"
    values = cast("dict[str, object]", table)
    for key, v in sorted(values.items()):
        if not isinstance(v, int) or isinstance(v, bool) or not OOM_FLOOR < v <= OOM_TOP:
            return {}, f"{where} {key} = {v!r}: not an integer above {OOM_FLOOR}, at most {OOM_TOP}"
    if "worker" not in values:
        return {}, f"{where}: no worker (the value of every role it does not name)"
    return cast("dict[str, int]", values), ""


def prefer(pids: list[int], adj: int) -> str:
    """ADJ written as each of PIDS' oom_score_adj (an unprivileged process may raise its own
    user's), '' or why it failed; a process ended since is skipped."""
    for pid in pids:
        try:
            Path(f"/proc/{pid}/oom_score_adj").write_text(f"{adj}\n")
        except (FileNotFoundError, ProcessLookupError):  # noqa: PERF203 (each pid its own answer)
            pass
        except OSError as e:
            return f"oom_score_adj {adj} on pid {pid}: {e}"
    return ""


def adopt(pane: str, role: str, name: str) -> int:
    """PANE's shell into a new agent scope with ROLE's out-of-memory preference, labelled with
    ROLE and NAME (module docstring). The one place an agent's launch is decided: macOS unscoped;
    on Linux a failed adoption refuses, the one branch that could become an unscoped launch (owner
    question open, #1000)."""
    if platform.system() == "Darwin":
        return 0
    pid = shell_pid(pane)
    unit = f"{PREFIX}{pane}-{secrets.token_hex(4)}.scope"
    why = "herdr names no shell for the pane" if pid is None else ""
    adj, bad = oom_adj(role)
    # Set on the shell first, so all it starts from here inherits it; the members after.
    bad = bad or (prefer([pid], adj) if pid is not None else "")
    if bad:
        return unpreferred(bad)
    if pid is not None:
        # systemd-run cannot adopt a running pid, and agent start types `pi ARGS` itself.
        why = start_scope(unit, [pid])
        if not why:
            return sweep(pid, pane, unit, adj, (role, name, str(int(time.time()))))
    uid = os.getuid()
    sys.stderr.write(
        f"herdr-spawn: could not start the agent in its own systemd user scope ({why}); it needs a"
        " reachable systemd user manager (on a server: loginctl enable-linger"
        f" {os.environ.get('USER', '$USER')}, then XDG_RUNTIME_DIR=/run/user/{uid})\n"
    )
    return REFUSED


def start_scope(unit: str, pids: list[int], extra: tuple[tuple[str, ...], ...] = ()) -> str:
    """UNIT started as a transient scope holding PIDS, through systemd's own D-Bus
    StartTransientUnit (the PIDs adopt and a run start already running), with EXTRA properties
    beside its own (each: name, D-Bus signature, its values as busctl takes them), and waited
    until active: '' or why not (busctl's own error, or never active)."""
    props = [("PIDs", "au", str(len(pids)), *map(str, pids))]
    props += [("CollectMode", "s", "inactive-or-failed"), ("TimeoutStopUSec", "t", "10000000")]
    # A member the kernel kills for memory ends alone; Pi and the scope live on (systemd's
    # DefaultOOMPolicy=stop would stop the whole scope): director's ruling on #1557.
    props += [("OOMPolicy", "s", "continue"), *extra]
    call = ["busctl", "--user", "call", "org.freedesktop.systemd1", "/org/freedesktop/systemd1"]
    call += ["org.freedesktop.systemd1.Manager", "StartTransientUnit", "ssa(sv)a(sa(sv))"]
    call += [unit, "fail", str(len(props)), *(x for p in props for x in p), "0"]
    try:
        p = subprocess.run(call, capture_output=True, text=True, check=False)
    except OSError as e:
        return f"busctl: {e}"
    if p.returncode != 0:
        return f"busctl: {(p.stderr or p.stdout).strip() or 'failed'}"
    # It only queues the job: wait until the PIDs are members, or what they start next escapes.
    for _ in range(50):
        active = ["systemctl", "--user", "is-active", "-q", unit]
        if subprocess.run(active, check=False).returncode == 0:
            return ""
        time.sleep(0.1)
    return f"{unit} never became active"


def sweep(pid: int, pane: str, unit: str, adj: int, labels: tuple[str, str, str]) -> int:
    """ADJ on every member of UNIT, PID's new scope (any forked before PID had it), and LABELS,
    its role, name and start time, on its cgroup, with the run whose tree spawned it (COVER) when
    one did; 0, or the refusal."""
    cg = scope_of(pid, pane) or ""
    try:
        pids = Path(f"/sys/fs/cgroup{cg}/cgroup.procs").read_text().split() if cg else []
    except OSError:
        pids = []
    bad = prefer([int(x) for x in pids], adj) if cg.endswith(f"/{unit}") else ""
    if bad:
        return unpreferred(bad)
    if not cg.endswith(f"/{unit}"):
        return 0
    try:
        pairs = [*zip((ROLE_ATTR, NAME_ATTR, STARTED_ATTR), labels, strict=True)]
        for attr, v in pairs + [(COVER, r) for r in runs_above(os.getpid())[:1]]:
            os.setxattr(f"/sys/fs/cgroup{cg}", attr, v.encode())
    except OSError as e:
        sys.stderr.write(
            f"herdr-spawn: could not write {ROLE_ATTR}, {NAME_ATTR}, {STARTED_ATTR}, {COVER}"
            f" on {unit}"
            f" ({e}); not started unlabelled, or octo-feather-scratch's memory admission could not"
            " reckon it\n"
        )
        return REFUSED
    return 0


def unpreferred(bad: str) -> int:
    """The refusal of an agent its out-of-memory preference could not be given: BAD, why."""
    sys.stderr.write(
        f"herdr-spawn: could not give the agent its out-of-memory preference ({bad}); not started"
        " unpreferred, or an out-of-memory kill could take the user manager (#1557)\n"
    )
    return REFUSED


def members(target: str) -> list[Pane]:
    """The panes TARGET, a tab (with a colon) or a space, holds."""
    shown = panes(target.split(":", 1)[0])
    return [p for p in shown if ":" not in target or p.tab_id == target]


def close(target: str, out: TextIO = sys.stdout, *, parked: bool = False) -> int:
    """Close TARGET through Herdr, then stop its panes' agent scopes (module docstring); the
    report on OUT. Each closed agent's scratch root removed, unless PARKED (park keeps it)."""
    kind = "tab" if ":" in target else "space"
    shown = members(target)
    scopes: list[str] = []
    unowned: list[str] = []
    sessions: list[str] = []
    peaks: list[Peak] = []
    for p in shown:
        info = process_info(p.pane_id)
        pid = info.shell_pid
        got = pi_session(info)  # a herdr-spawn session, as park reads it
        env = environ(got[0].pid) if got else {}
        agent = ("", "")  # its role and session
        if got and env.get("OCTO_FEATHER_SESSION_ID") == got[1] and SESSION.fullmatch(got[1]):
            sessions.append(got[1])
            agent = (env.get("OCTO_FEATHER_ROLE", ""), got[1])
        cg = scope_of(pid, p.pane_id) if pid is not None else None
        if cg is None:
            unowned.append(p.pane_id)
        else:
            scopes.append(cg)
            peaks.append(peak_of(p.pane_id, cg, *agent))
    verb = ["tab", "close"] if kind == "tab" else ["workspace", "close"]
    rc = subprocess.run(["herdr", *verb, target], capture_output=True, check=False).returncode  # noqa: S607
    killed = 0
    for cg in scopes:
        try:
            n = len(Path(f"/sys/fs/cgroup{cg}/cgroup.procs").read_text().split())
        except OSError:
            n = 0  # emptied and collected since
        stop = ["systemctl", "--user", "stop", cg.rsplit("/", 1)[-1]]
        if subprocess.run(stop, capture_output=True, check=False).returncode == 0:
            killed += n
    if rc == 0 and sessions:  # each closed agent's own Herdr extension (herdr-spawn)
        state = [str(KIT / "scripts" / "octo-feather-state")]
        top = subprocess.run(state, capture_output=True, text=True, check=False).stdout.strip()
        for session in sessions if top else []:
            shutil.rmtree(Path(top, "herdr-pi", session), ignore_errors=True)
    # Each closed agent's TMPDIR (herdr-spawn). A scope stop that failed, or an unowned pane, may
    # leave a process in it: the scratch command removes no root a process uses, it names it.
    if rc == 0 and sessions and not parked:
        scratch = [str(KIT / "scripts" / "octo-feather-scratch"), "close", *sessions]
        subprocess.run(scratch, stdout=subprocess.DEVNULL, check=False)
    report = f"{kind}={target} {kind}_close_rc={rc} killed={killed}{peaks_field(peaks)}"
    out.write(report + (f" unowned={','.join(unowned)}" if unowned else "") + "\n")
    out.flush()
    record_peaks(peaks, "park" if parked else "close")
    return rc


@dataclass(frozen=True)
class Peak:
    """An owned pane's agent scope and its memory.peak (module docstring, close)."""

    pane: str
    scope: str  # its unit
    role: str  # its herdr-spawn Pi's, '' with none
    session: str
    peak: int | None  # bytes, None when unreadable
    why: str  # why unreadable


def peak_of(pane: str, cg: str, role: str, session: str) -> Peak:
    """PANE's agent scope at cgroup CG with its memory.peak, read now."""
    unit = cg.rsplit("/", 1)[-1]
    try:
        peak = int(Path(f"/sys/fs/cgroup{cg}/memory.peak").read_text())
    except (OSError, ValueError) as e:
        return Peak(pane, unit, role, session, None, str(e))
    return Peak(pane, unit, role, session, peak, "")


def peaks_field(peaks: list[Peak]) -> str:
    """The close line's memory_peak= field for PEAKS, '' with none (module docstring, close)."""
    shown = (f"{x.pane}={'unreadable' if x.peak is None else x.peak}" for x in peaks)
    return f" memory_peak={','.join(shown)}" if peaks else ""


def record_peaks(peaks: list[Peak], ended: str) -> None:
    """Each of PEAKS appended to the scratch peaks file, ENDED close or park; each not recorded
    named on stderr with why (module docstring, close)."""
    for p in peaks:
        cls, why = role_class(p.role) if p.role else ("", "no herdr-spawn Pi with a role in it")
        if p.peak is None:
            why = (
                f"{p.scope} memory.peak unreadable ({p.why}; Linux 5.19 or later with the memory"
                " controller has it)"
            )
        if not why:
            call = [str(KIT / "scripts" / "octo-feather-scratch"), "agent-peak", f"--role={p.role}"]
            call += [f"--class={cls}", f"--pane={p.pane}", f"--session={p.session}"]
            call += [f"--scope={p.scope}", f"--memory-peak={p.peak}", f"--ended={ended}"]
            if subprocess.run(call, check=False).returncode != 0:
                why = "octo-feather-scratch agent-peak refused it (above)"
        if why:
            sys.stderr.write(f"herdr-close: {p.pane}'s memory peak not recorded: {why}\n")


def found(answer: object, where: str, key: str, fields: set[str], need: str) -> str:
    """NEED of the answer's result[KEY], a record of FIELDS, of type KEY_info (module docstring:
    agent get, tab get)."""
    got = result(answer, where, f"{key}_info", key, typed=False)
    d = record(got, f"{where}: result.{key}", fields, {need})
    v = d[need]
    if not isinstance(v, str):
        msg = f"{where}: result.{key}.{need} not a string"
        raise BadAnswerError(msg)
    return v


def environ(pid: int) -> dict[str, str]:
    """PID's own environment, or {} when it cannot be read (gone, another user's)."""
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes()
    except OSError:
        return {}
    pairs = (x.decode(errors="replace").split("=", 1) for x in raw.split(b"\0") if b"=" in x)
    return dict(cast("tuple[str, str]", tuple(kv)) for kv in pairs)


def live_members(cg: str, own: set[int]) -> list[str]:
    """The scope CG's live processes outside OWN (the pane's shell and Pi): `PID COMMAND` each."""
    try:
        pids = [int(x) for x in Path(f"/sys/fs/cgroup{cg}/cgroup.procs").read_text().split()]
    except OSError:
        return []
    out: list[str] = []
    for pid in sorted(set(pids) - own):
        try:
            if Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z":
                continue
            cmd = (
                Path(f"/proc/{pid}/cmdline")
                .read_bytes()
                .replace(b"\0", b" ")
                .decode(errors="replace")
            )
        except (OSError, IndexError):
            continue  # ended since
        out.append(f"{pid} {cmd.strip()}")
    return out


def pi_session(info: ProcessInfo) -> tuple[Process, str] | None:
    """The foreground process launched with `--session-id S`, and S; or, its argv rewritten to
    `pi` (Pi's own title, #1543), the one whose own environ names S (OCTO_FEATHER_SESSION_ID)."""
    for p in info.foreground:
        argv = list(p.argv)
        if "--session-id" in argv[:-1]:
            return p, argv[argv.index("--session-id") + 1]
        if argv == ["pi"] and environ(p.pid).get("OCTO_FEATHER_SESSION_ID"):
            return p, environ(p.pid)["OCTO_FEATHER_SESSION_ID"]
    return None


def park(pane: str) -> int:
    """Park PANE's idle agent (module docstring): its metadata only from the Pi process Herdr
    names for it, never another process's; refused while its scope runs anything else."""
    if platform.system() == "Darwin":
        sys.stderr.write(
            "herdr-close --park: not on macOS (it reads the pane's Pi session from /proc); not"
            " parked. Leave the agent running, or close its tab with herdr-close and relaunch it"
            " fresh when needed\n"
        )
        return REFUSED
    info = process_info(pane)
    got = pi_session(info)
    env = environ(got[0].pid) if got else {}
    if got is None or env.get("OCTO_FEATHER_SESSION_ID") != got[1]:
        seen = "; ".join(
            f"pid {p.pid} argv: {' '.join(p.argv)} (OCTO_FEATHER_SESSION_ID"
            f" {environ(p.pid).get('OCTO_FEATHER_SESSION_ID') or 'unset'})"
            for p in info.foreground
        )
        sys.stderr.write(
            f"herdr-close: no herdr-spawn Pi session in {pane}; not parked: looked for its own Pi"
            " process (argv `--session-id S`, or argv `pi` as Pi rewrites it) with"
            " OCTO_FEATHER_SESSION_ID=S in that process's own environment; found"
            f" {seen or 'no foreground process'}. Fix: start the agent with herdr-spawn, or leave"
            " it running or close it with herdr-close\n"
        )
        return NOT_SPAWNED
    pi, session = got
    workspace = pane.split(":", 1)[0]
    shown = panes(workspace)
    me = next((p for p in shown if p.pane_id == pane), None)
    if me is None or me.agent_status not in ("idle", "done"):
        sys.stderr.write(f"herdr-close: {pane} is not idle; not parked\n")
        return NOT_NOW
    cg = scope_of(info.shell_pid, pane) if info.shell_pid is not None else None
    busy = live_members(cg, {pi.pid, info.shell_pid or 0}) if cg else []
    if busy:
        sys.stderr.write(
            f"herdr-close: {pane} not parked: its scope {cg.rsplit('/', 1)[-1] if cg else ''} runs"
            f" {len(busy)} other live process(es) park would end; nothing closed. Wait for them"
            " or end them, then park:\n" + "".join(f"  {x}\n" for x in busy)
        )
        return NOT_NOW
    where = f"herdr agent get {pane}"
    name = found(herdr("agent", "get", pane), where, "agent", AGENT_FIELDS, "name")
    where = f"herdr tab get {me.tab_id}"
    label = found(herdr("tab", "get", me.tab_id), where, "tab", TAB_FIELDS, "label")
    only = {p.tab_id for p in shown} == {me.tab_id}
    fields = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": "parked"}
    fields |= {"pane": pane, "name": name, "role": env.get("OCTO_FEATHER_ROLE", "")}
    fields |= {"cwd": pi.cwd, "session": session, "label": label}
    encode = [str(Path(__file__).resolve().parents[4] / "scripts" / "octo-feather-handoff")]
    fields |= {"parent": parent_now(encode[0], env, session)}
    encode += ["encode", *(x for k, v in fields.items() for x in ("--field", k, v))]
    line = subprocess.run(encode, capture_output=True, text=True, check=True).stdout
    # Its scratch root kept for the resume, marked before its processes end (herdr-spawn).
    scratch = [str(KIT / "scripts" / "octo-feather-scratch"), "park", session]
    subprocess.run(scratch, stdout=subprocess.DEVNULL, check=False)
    rc = close(workspace if only else me.tab_id, sys.stderr, parked=True)
    if rc != 0:
        return rc
    # Its processes ended by the close: the root bounded, its line on stderr; a park all the same
    # whatever the trim did (octo-feather-scratch --help, park).
    subprocess.run([*scratch[:2], "--trim", session], stdout=subprocess.DEVNULL, check=False)
    caller = os.environ.get("HERDR_PANE_ID", "")
    log = [encode[0], "park", "--caller", caller]
    rc_log = subprocess.run(log, input=line, text=True, check=False).returncode
    if rc_log == 65:  # noqa: PLR2004 (octo-feather-handoff park: no log owns the line)
        who = f"pane {caller}" if caller else "the caller (no HERDR_PANE_ID)"
        sys.stderr.write(
            f"herdr-close: no hand-off log recorded this park: neither {pane} nor {who} owns one"
            " (no lane record's supervisor, not director.toml's pane); its parked line:\n" + line
        )
    elif rc_log != 0:
        sys.stderr.write(
            "herdr-close: park not recorded in its hand-off log (error above); parked, its"
            " parked line:\n" + line
        )
    return rc


def parent_now(handoff: str, env: dict[str, str], session: str) -> str:
    """The parked Pi's parent (herdr-comms SKILL.md, Park an idle agent): HANDOFF's `parent` run
    with its SESSION and ENV's role; ENV's OCTO_FEATHER_PARENT when that fails."""
    frozen = env.get("OCTO_FEATHER_PARENT", "")
    me = {"OCTO_FEATHER_SESSION_ID": session, "OCTO_FEATHER_ROLE": env.get("OCTO_FEATHER_ROLE", "")}
    call = [handoff, "parent", frozen]
    got = subprocess.run(call, capture_output=True, text=True, check=False, env=os.environ | me)
    return got.stdout.strip() if got.returncode == 0 and got.stdout.strip() else frozen


def agent_name(pane: str) -> str:
    """The name Herdr gives PANE's agent, '' when it has none or finds no agent there."""
    try:
        answer = herdr("agent", "get", pane)
    except HerdrFailedError as e:
        if "agent_not_found" in str(e):
            return ""
        raise
    where = f"herdr agent get {pane}"
    got = result(answer, where, "agent_info", "agent", typed=False)
    got = record(got, f"{where}: result.agent", AGENT_FIELDS, set())
    name = got.get("name")
    if name is not None and not isinstance(name, str):
        msg = f"{where}: result.agent.name: not a string or null"
        raise BadAnswerError(msg)
    return name or ""


def close_recorded(target: str) -> int:
    """herdr-close's plain close, recorded in the caller's own hand-off log (module docstring)."""
    me = os.environ.get("HERDR_PANE_ID", "")
    agents: list[dict[str, str]] = []
    for p in members(target) if me else []:
        got = pi_session(process_info(p.pane_id))
        role = environ(got[0].pid).get("OCTO_FEATHER_ROLE", "") if got else ""
        fields = {"pane": p.pane_id, "name": agent_name(p.pane_id), "role": role}
        agents.append(fields | {"session": got[1] if got else ""})
    rc = close(target)
    if rc != 0:
        return rc
    rc_log = 65
    if me:
        handoff = [str(Path(__file__).resolve().parents[4] / "scripts" / "octo-feather-handoff")]
        lines = "".join(json.dumps(x) + "\n" for x in agents)
        log = subprocess.run(
            [*handoff, "close", "--caller", me], input=lines, text=True, check=False
        )
        rc_log = log.returncode
    if rc_log == 65:  # noqa: PLR2004 (octo-feather-handoff close: the caller owns no log)
        who = f"pane {me}" if me else "the caller (no HERDR_PANE_ID)"
        sys.stderr.write(
            f"herdr-close: no hand-off log recorded this close: {who} owns none (no lane record's"
            " supervisor, not director.toml's pane)\n"
        )
    elif rc_log != 0:
        sys.stderr.write(
            "herdr-close: close not recorded in the caller's hand-off log (error above); closed\n"
        )
    return rc


def main() -> int:
    want = 5 if sys.argv[1:2] == ["adopt"] else 3
    if len(sys.argv) != want or sys.argv[1] not in ("adopt", "close", "park"):
        sys.stderr.write(__doc__ or "")
        return 64
    verb, arg = sys.argv[1:3]
    who, after = (
        ("herdr-spawn", "not started") if verb == "adopt" else ("herdr-close", "nothing closed")
    )
    try:
        if verb == "adopt":
            return adopt(arg, sys.argv[3], sys.argv[4])
        return {"close": close_recorded, "park": park}[verb](arg)
    except HerdrFailedError as e:
        sys.stderr.write(f"{who}: {e}; {after}\n")
        return e.rc
    except BadAnswerError as e:
        sys.stderr.write(f"{who}: malformed Herdr answer: {e}; {after}\n")
        return BAD_ANSWER


if __name__ == "__main__":
    sys.exit(main())
