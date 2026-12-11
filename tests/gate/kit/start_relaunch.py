"""The director relaunch's refusals (comms spec #director-relaunch; #1310), through
`octo-feather-start` with the testkit's Herdr stand-in (testkit/herdr.py, its FAKE_HERDR world)
and real processes standing in for the director's shell and Pi.

A director at w0:p1 in workspace `director`, its Pi a herdr-spawn one on session D1, named by
director.toml. relaunch_busy: its turn outlasts `--relaunch --wait 1`: refused, exit 75, naming
the busy director; relaunch_short_wait: idle, but --wait 31 leaves no full gap for the fourth
read: refused, exit 75. relaunch_own_scope: run by a detached job inside the director pane's agent
scope with no HERDR_PANE_ID, then with HERDR_PANE_ID that pane from outside: refused, exit 64,
naming it (end to end: a real scope, its two paths in its docstring).
resume_same_session: `--director --resume D1` beside it: refused, exit 73, naming w0:p1. Each
leaves Herdr's world, director.toml and the director's Pi as they were: nothing parked, closed or
spawned.
replace_outgoing (comms #acceptance-director-replace-outgoing): `--replace` with HERDR_PANE_ID the
director's pane refused, exit 64, nothing changed; then from outside it: exit 0, a fresh director
at a new pane in workspace `director` that Herdr and director.toml name, the old one's tab still
open under `director-outgoing-<UTC>` with its Pi live, told it is no longer the director; the new
pane told once what it replaced; the kickoff line printed. replace_none: director.toml naming a
pane Herdr no longer knows: `--replace` just spawns (no wait, nothing renamed).
relaunch_report, replace_report (comms #acceptance-director-relaunch, #acceptance-director-replace):
a supervisor the director started (`octo-feather-start --issue`, from its pane), its
`herdr-say --parent` reaching w0:p1; after `--relaunch`, or `--replace`, from outside the pane,
the same command, with nothing else run between, reaches the new pane alone (why, with no hand
step: comms #director-relaunch)."""

from __future__ import annotations

import configparser
import json
import os
import re
import secrets
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from agent_scope import labelled
from scratch_need import memory_kit
from testkit import ROOT, Scratch, kit, main, unroute

PI = ["python3", "-c", "import time; time.sleep(300)", "--session-id", "D1"]  # a stand-in Pi


def show(line: str) -> None:
    """One observation on stdout, for the qc demo's output."""
    sys.stdout.write(line + "\n")


def director(
    s: Scratch, status: str, pane: str = "w0:p1"
) -> tuple[Path, list[subprocess.Popen[bytes]]]:
    """S's world: a target repo, director.toml naming PANE (w0:p1), its workspace labelled
    `director`, the director there in STATUS, its shell and its Pi (on session D1) live stand-in
    processes.
    The Herdr world's dir, and the Pi and the shell."""
    d = s.root / "herdr"
    d.mkdir()
    unroute(s)
    s.env |= {"FAKE_HERDR": str(d), "HERDR_SESSION": f"relaunch-{os.getpid()}"}
    s.identity()
    s.git(s.root, "init", "-q", "-b", "main", "target")
    state = s.home / ".local" / "state" / "octo-feather" / "sessions" / s.env["HERDR_SESSION"]
    state.mkdir(parents=True)
    (state / "director.toml").write_text(f'pane = "{pane}"\n')
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with (state / "director.handoffs.jsonl").open("a") as f:  # a reflection just ran: none due
        f.write(json.dumps({"at": stamp, "kind": "reflection"}) + "\n")
    env = s.env | {"OCTO_FEATHER_SESSION_ID": "D1", "OCTO_FEATHER_ROLE": "director"}
    pi = subprocess.Popen(PI, cwd=s.root / "target", env=env, start_new_session=True)
    shell = subprocess.Popen(["sleep", "300"], start_new_session=True)  # noqa: S607
    w, n = pane.split(":p")
    me = {"name": "director", "pane_id": pane, "workspace_id": w, "tab_id": f"{w}:t{n}"}
    me |= {"agent_status": status, "shell_pid": shell.pid, "pi_pid": pi.pid, "label": "director"}
    (d / "agents.json").write_text(json.dumps({pane: me}))
    (d / "workspaces.json").write_text(json.dumps({w: "director"}))
    return d, [pi, shell]


def snapshot(s: Scratch, d: Path) -> tuple[str, str]:
    """Herdr's world and director.toml, as text."""
    state = s.home / ".local" / "state" / "octo-feather" / "sessions" / s.env["HERDR_SESSION"]
    return (d / "agents.json").read_text(), (state / "director.toml").read_text()


def unchanged(s: Scratch, d: Path, before: tuple[str, str], pi: subprocess.Popen[bytes]) -> None:
    """Nothing parked, closed or spawned; director.toml and the director's Pi as they were."""
    assert snapshot(s, d) == before, (snapshot(s, d), before)
    calls = (d / "log").read_text().splitlines() if (d / "log").exists() else []
    acts = ("tab close", "workspace close", "tab create", "workspace create", "agent start")
    assert not [x for x in calls if x.startswith(acts)], calls
    assert pi.poll() is None, "the director's Pi ended"


def start(*argv: str) -> list[str]:
    return [kit("octo-feather-start"), "--director", *argv]


def relaunch_busy(s: Scratch) -> None:
    """comms #acceptance-director-relaunch-busy."""
    d, procs = director(s, "working")
    pi = procs[0]
    before = snapshot(s, d)
    try:
        ran = s.run([*start("--relaunch", "--wait", "1", "--cwd", str(s.root / "target"))], want=75)
        assert "busy" in ran.err, ran.err
        assert "w0:p1" in ran.err, ran.err
        unchanged(s, d, before, pi)
        show(f"--relaunch --wait 1, director working: exit 75: {ran.err.strip()}")
    finally:
        for p in procs:
            p.kill()


def relaunch_short_wait(s: Scratch) -> None:
    """comms #acceptance-director-relaunch-busy, the wait's bound: an idle director and --wait 31,
    room for reads at 0, 15 and 30 s but not the fourth, 15 s after the third: refused, exit 75,
    nothing changed (#1141 design: 4 reads 15 s apart; a shortened last gap never counts)."""
    d, procs = director(s, "idle")
    pi = procs[0]
    before = snapshot(s, d)
    try:
        t0 = time.monotonic()
        cmd = start("--relaunch", "--wait", "31", "--cwd", str(s.root / "target"))
        ran = s.run(cmd, want=75)
        took = time.monotonic() - t0
        assert "w0:p1 is not settled" in ran.err, ran.err
        assert took < 45, took  # the fourth read's earliest time
        unchanged(s, d, before, pi)
        show(f"--relaunch --wait 31, director idle: exit 75 after {took:.0f} s: {ran.err.strip()}")
    finally:
        for p in procs:
            p.kill()


AGENT_SCOPE = re.compile(
    r"/user@\d+\.service/(?:.*/)?octo-feather-agent-(w[^/]*:p[^/]*)-[0-9a-f]{8}\.scope$"
)
AGENT_UNIT = re.compile(r"octo-feather-agent-(w[^/]*:p[^/]*)-[0-9a-f]{8}\.scope")
UNIT_NAME = re.compile(r"[A-Za-z0-9:_.\\@-]+\.[a-z]+")  # a unit name: systemd.unit(5)


class _Repeated(dict[str, object]):
    """configparser's dict_type that keeps each assignment of a repeated key (a unit file may
    repeat one: systemd.syntax(7)), so its value reads back one assignment per line."""

    def __setitem__(self, key: str, value: object) -> None:
        old = self.get(key)
        if isinstance(old, list) and isinstance(value, list):
            cast("list[object]", old).extend(cast("list[object]", value))
        else:
            super().__setitem__(key, value)


@dataclass(frozen=True)
class RunUnit:
    """A transient unit file's [Unit] section as this test uses it: the units BindsTo= names."""

    binds_to: tuple[str, ...]


def run_unit(unit: Path) -> RunUnit:
    """UNIT, a transient unit file systemd wrote, parsed and validated once, here: an INI
    (systemd.syntax(7)) read by stdlib configparser, with repeated keys kept, '=' its only
    delimiter, keys case-sensitive and no interpolation; [Unit] BindsTo= each assignment a list
    of unit names, an empty one resetting it, as systemd.unit(5) reads it. The kit's scripts stay
    stdlib-only (AGENTS.md Rules; quality spec #edge-validation-kit): that is the reason this
    check is hand-written. A file that does not parse, or a field that does not validate, fails
    the scenario naming the file and the field."""
    ini = configparser.RawConfigParser(
        dict_type=_Repeated,  # pyright: ignore[reportArgumentType]
        strict=False,
        delimiters=("=",),
        comment_prefixes=("#", ";"),
        empty_lines_in_values=False,
        interpolation=None,
    )
    ini.optionxform = str  # type: ignore[assignment,method-assign]
    try:
        ini.read_string(unit.read_text(), source=str(unit))
    except configparser.Error as e:
        msg = f"{unit}: not a unit file: {e}"
        raise AssertionError(msg) from e
    assert ini.has_section("Unit"), f"{unit}: no [Unit] section: {ini.sections()}"
    names: list[str] = []
    for line in ini.get("Unit", "BindsTo", fallback="").splitlines():
        names = names + line.split() if line.strip() else []
    bad = [n for n in names if not UNIT_NAME.fullmatch(n)]
    assert not bad, f"{unit}: [Unit] BindsTo: not a unit name: {bad}"
    return RunUnit(binds_to=tuple(names))


def bus() -> bool:
    """The box's systemd user manager starts a scope for this process."""
    probe = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "true"]
    return subprocess.run(probe, capture_output=True, check=False).returncode == 0


def own_agent_scope() -> str:
    """The pane of the kit agent scope this process runs under: its own scope (/proc/self/cgroup)
    when that is one, else, in a run's scope, the agent scope systemd's own record of that unit
    binds it to (BindsTo= in the user manager's transient unit file, readable with no manager, as
    in a qc sandbox); '' when none."""
    cg = Path("/proc/self/cgroup").read_text().strip()
    if m := AGENT_SCOPE.search(cg):
        return m.group(1)
    unit = Path(f"/run/user/{os.getuid()}/systemd/transient") / cg.rsplit("/", 1)[-1]
    binds = run_unit(unit).binds_to if "/user@" in cg and unit.is_file() else ()
    panes = [m.group(1) for b in binds if (m := AGENT_UNIT.fullmatch(b))]
    return panes[0] if panes else ""


def scope_pane(reachable: bool) -> str:  # noqa: FBT001
    """The director pane of the real agent scope a scenario runs in: w0:p1, a new scope made for
    it, when REACHABLE (a user manager answers); else own_agent_scope's. Neither: fails, naming
    why."""
    pane = "w0:p1" if reachable else own_agent_scope()
    if not pane:
        msg = "no real agent scope: no user manager answers, and this process sits in no kit"
        msg += f" agent scope ({Path('/proc/self/cgroup').read_text().strip()})"
        raise AssertionError(msg)
    return pane


def relaunch_own_scope(s: Scratch) -> None:
    """comms #acceptance-director-relaunch-own-scope: the director's shell in its own agent
    scope, and from it a detached job, with no HERDR_PANE_ID of its own, running the relaunch;
    then the relaunch from outside with HERDR_PANE_ID the director's pane. The scope is real, by
    the first path the box gives: (1) a reachable user manager: a new scope for director w0:p1,
    made by systemd-run as herdr-spawn's adopt names one; (2) else the kit agent scope this
    process already runs under, its own or, inside a run, its caller's (own_agent_scope; the qc
    sandbox reaches no manager): its pane is the director's, the shell and the job inherit it.
    Neither: the scenario fails, naming why."""
    reachable = bus()
    pane = scope_pane(reachable)
    unit = f"octo-feather-agent-{pane}-{secrets.token_hex(4)}.scope"  # as adopt names it
    out, rc, go = s.root / "job.out", s.root / "job.rc", s.root / "go"
    d, procs = director(s, "idle", pane)
    pi = procs[0]
    cmd = start("--relaunch", "--wait", "1", "--cwd", str(s.root / "target"))
    # The shell detaches the job (its own session, reparented, in the scope), which starts once
    # Herdr's world names the shell as the director pane's.
    job = f'while [ ! -e "{go}" ]; do sleep 0.05; done; "$@" >"{out}" 2>&1; echo $? >"{rc}"'
    script = f"(setsid sh -c '{job}' _ \"$@\" </dev/null &); exec sleep 300"
    run = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    sh = ["sh", "-c", script, "_", *cmd]
    shell = subprocess.Popen([*run, *labelled(*sh)] if reachable else sh, env=s.env)
    procs.append(shell)
    try:
        agents = json.loads((d / "agents.json").read_text())
        agents[pane]["shell_pid"] = shell.pid
        (d / "agents.json").write_text(json.dumps(agents))
        before = snapshot(s, d)
        go.touch()
        for _ in range(600):
            if rc.is_file() and rc.read_text().strip():
                break
            time.sleep(0.05)
        said = out.read_text() if out.is_file() else f"(no job output: {out})"
        assert rc.is_file(), said
        assert rc.read_text().strip() == "64", (rc.read_text(), said)
        assert f"director pane {pane}'s agent scope octo-feather-agent-{pane}-" in said, said
        unchanged(s, d, before, pi)
        how = f"new scope {unit}" if reachable else f"its own agent scope (pane {pane})"
        show(f"--relaunch from a detached job in {how}: exit 64: {said.strip()}")
        ran = s.run(cmd, env={"HERDR_PANE_ID": pane}, want=64)
        assert f"HERDR_PANE_ID is the director's pane {pane}" in ran.err, ran.err
        unchanged(s, d, before, pi)
        show(f"--relaunch with HERDR_PANE_ID={pane}: exit 64: {ran.err.strip()}")
    finally:
        for p in procs:
            p.kill()
        if reachable:
            stop = ["systemctl", "--user", "stop", unit]
            subprocess.run(stop, check=False, capture_output=True)


def relaunch_own_scope_in_run(s: Scratch) -> None:
    """comms #acceptance-director-relaunch-own-scope from inside a run (#1597): relaunch_own_scope
    run as `octo-feather-scratch run probe` runs it in the director pane's agent scope (a real one,
    octo-feather-agent-w0:p1-<hex>.scope), so in a run scope bound to that agent scope, with no user
    manager reachable inside: its fallback finds pane w0:p1, the scope made here, as the run
    scope's BindsTo (systemd's record), and the relaunch is refused there, exit 64. With no user
    manager here either (a qc capture's sandbox), the agent scope is the one this process already
    runs under (scope_pane, as relaunch_own_scope takes it), the run nested in the caller's."""
    reachable = bus()
    pane = scope_pane(reachable)
    unit = f"octo-feather-agent-{pane}-{secrets.token_hex(4)}.scope"  # as adopt names it
    for name in ("busctl", "systemctl"):  # the box's real manager makes the run scope
        (s.bin / name).unlink(missing_ok=True)
    if reachable:  # a top-level run, its own scope; else nested in the caller's run (#1671)
        s.env.pop("OCTO_FEATHER_SCRATCH_ROOT", None)
    s.env |= {"XDG_STATE_HOME": str(s.root / "state"), "HERDR_SESSION": ""}
    made = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--unit", unit]
    agent = [*made, *labelled()] if reachable else []
    off = ["env", "-u", "DBUS_SESSION_BUS_ADDRESS", f"XDG_RUNTIME_DIR={s.root}/none"]
    me = [sys.executable, __file__, "relaunch_own_scope"]
    # a top-level run (its own scope), admitted at a kit copy's small seeded needs, never the box's
    # (scratch_need.py memory_kit; #1671)
    scratch = memory_kit(s)
    try:
        ran = s.run([*agent, scratch, "run", "probe", "--", *off, *me])
    finally:
        if reachable:
            stop = ["systemctl", "--user", "stop", unit]
            subprocess.run(stop, check=False, capture_output=True)
    assert f"--relaunch from a detached job in its own agent scope (pane {pane})" in ran.out, ran
    how = unit if reachable else f"this process's agent scope (pane {pane})"
    show(f"in a run scope bound to {how}: {ran.out}")


def resume_same_session(s: Scratch) -> None:
    """comms #acceptance-director-relaunch-same-session."""
    d, procs = director(s, "idle")
    pi = procs[0]
    before = snapshot(s, d)
    try:
        ran = s.run([*start("--resume", "D1", "--cwd", str(s.root / "target"))], want=73)
        assert "w0:p1" in ran.err, ran.err
        assert "D1" in ran.err, ran.err
        unchanged(s, d, before, pi)
        show(f"--director --resume D1 beside the director on D1: exit 73: {ran.err.strip()}")
    finally:
        for p in procs:
            p.kill()


def prompts(d: Path) -> list[tuple[str, str]]:
    """Each message Herdr's world delivered: (pane, text)."""
    f = d / "prompts"
    lines = f.read_text().splitlines() if f.exists() else []
    return [cast("tuple[str, str]", tuple(x.split("\t", 1))) for x in lines]


def new_pane(out: str) -> str:
    """The pane= of the start's line, '' with none."""
    return next((x[5:] for x in out.split() if x.startswith("pane=")), "")


def replace_outgoing(s: Scratch) -> None:
    """comms #acceptance-director-replace-outgoing (module docstring)."""
    d, procs = director(s, "idle")
    pi = procs[0]
    before = snapshot(s, d)
    state = s.home / ".local" / "state" / "octo-feather" / "sessions" / s.env["HERDR_SESSION"]
    cmd = start("--replace", "--wait", "60", "--cwd", str(s.root / "target"))
    try:
        ran = s.run(cmd, env={"HERDR_PANE_ID": "w0:p1"}, want=64)
        assert "HERDR_PANE_ID is the director's pane w0:p1" in ran.err, ran.err
        unchanged(s, d, before, pi)
        show(f"--replace with HERDR_PANE_ID=w0:p1: exit 64: {ran.err.strip()}")
        t0 = time.monotonic()
        ran = s.run(cmd)
        took = time.monotonic() - t0
        new = new_pane(ran.out)
        agents = json.loads((d / "agents.json").read_text())
        old = agents["w0:p1"]
        assert took >= 45, took  # 4 idle reads 15 s apart
        assert new not in ("", "w0:p1"), ran.out
        assert agents[new]["name"] == "director", agents
        assert agents[new]["workspace_id"] == "w0", agents  # beside the old tab
        assert re.fullmatch(r"director-outgoing-\d{8}t\d{4}z", str(old["name"])), old
        assert old["tab_id"] == "w0:t1", old
        assert pi.poll() is None, "the old director's Pi ended"
        toml = (state / "director.toml").read_text()
        assert toml == f'pane = "{new}"\n', toml
        told = prompts(d)
        bye = [t for p, t in told if p == "w0:p1"]
        assert len(bye) == 1, told
        assert "you are no longer the director" in bye[0], bye
        assert "no writes to director.toml or the director log" in bye[0], bye
        hello = [t for p, t in told if p == new]
        assert len(hello) == 1, told
        assert "replacing pane w0:p1, session D1" in hello[0], hello
        assert str(state / "director.handoffs.jsonl") in hello[0], hello
        assert "send the director its /goal" in ran.err, ran.err
        calls = (d / "log").read_text().splitlines()
        assert not [x for x in calls if x.startswith(("tab close", "workspace close"))], calls
        show(f"--replace after {took:.0f} s: {ran.out}; old w0:p1 now {old['name']}")
        show(f"w0:p1 told: {bye[0]}")
        show(f"{new} told: {hello[0]}")
    finally:
        for p in procs:
            p.kill()


def replace_none(s: Scratch) -> None:
    """comms #acceptance-director-replace-outgoing, no live director (module docstring)."""
    d, procs = director(s, "idle")
    for p in procs:
        p.kill()
    (d / "agents.json").write_text("{}")
    state = s.home / ".local" / "state" / "octo-feather" / "sessions" / s.env["HERDR_SESSION"]
    ran = s.run(start("--replace", "--wait", "60", "--cwd", str(s.root / "target")))
    new = new_pane(ran.out)
    assert new, ran.out
    toml = (state / "director.toml").read_text()
    assert toml == f'pane = "{new}"\n', toml
    calls = (d / "log").read_text().splitlines()
    assert not [x for x in calls if x.startswith("agent rename")], calls
    # No wait: the settle wait's reads of a director's status (`herdr pane list`) never made.
    assert not [x for x in calls if x.startswith("pane list")], calls
    hello = [t for p, t in prompts(d) if p == new]
    assert len(hello) == 1, prompts(d)
    assert "the previous director already gone" in hello[0], hello
    show(f"--replace with no live director: {ran.out}; {new} told: {hello[0]}")


def supervisor(s: Scratch, d: Path) -> tuple[str, dict[str, str]]:
    """Supervisor gh7, started from the director's pane w0:p1 by `octo-feather-start --issue 7`, the
    launch `octo-feather-lane start` runs: its pane, and the env its pane runs with as herdr-spawn
    gave it (Herdr's world keeps a tab's env), HERDR_PANE_ID its pane."""
    me = {"HERDR_PANE_ID": "w0:p1", "HERDR_WORKSPACE_ID": "w0", "OCTO_FEATHER_ROLE": "director"}
    me |= {"OCTO_FEATHER_SESSION_ID": "D1"}
    target = s.root / "target"
    ran = s.run([kit("octo-feather-start"), "--issue", "7", "--cwd", str(target)], env=me)
    pane = new_pane(ran.out)
    agents = json.loads((d / "agents.json").read_text())
    assert agents.get(pane, {}).get("name") == "gh7", (ran.out, agents)
    return pane, cast("dict[str, str]", agents[pane]["env"]) | {"HERDR_PANE_ID": pane}


def report(s: Scratch, env: dict[str, str], msg: str) -> None:
    """The supervisor's `herdr-say --parent MSG`, run with its pane's ENV: exit 0."""
    s.run([str(ROOT / ".agents/skills/herdr-comms/assets/herdr-say"), "--parent", msg], env=env)


def reached(d: Path, msg: str) -> list[str]:
    """Each pane Herdr's world delivered MSG to."""
    return [p for p, t in prompts(d) if t == msg]


def relaunch_report(s: Scratch) -> None:
    """comms #acceptance-director-relaunch: a supervisor the director started; the director
    relaunched (`--relaunch`, from outside its pane); the supervisor's `herdr-say --parent MSG`
    reaches the new director pane only, no hand step between (comms #director-relaunch)."""
    d, procs = director(s, "idle")
    try:
        sup, env = supervisor(s, d)
        report(s, env, "before the relaunch")
        assert reached(d, "before the relaunch") == ["w0:p1"], prompts(d)
        cmd = start("--relaunch", "--wait", "60", "--cwd", str(s.root / "target"))
        ran = s.run(cmd)
        new = new_pane(ran.out)
        assert new not in ("", "w0:p1", sup), ran.out
        report(s, env, "hello")
        assert reached(d, "hello") == [new], prompts(d)
        show(f"supervisor {sup}: --parent before the relaunch reached w0:p1")
        show(f"--relaunch: {ran.out}")
        show(f"supervisor {sup}: herdr-say --parent hello reached {new} only")
    finally:
        for p in procs:
            p.kill()


def replace_report(s: Scratch) -> None:
    """comms #acceptance-director-replace: as relaunch_report, the director replaced
    (`--replace`): MSG reaches the fresh director's pane, never the outgoing one."""
    d, procs = director(s, "idle")
    try:
        sup, env = supervisor(s, d)
        report(s, env, "before the replace")
        assert reached(d, "before the replace") == ["w0:p1"], prompts(d)
        cmd = start("--replace", "--wait", "60", "--cwd", str(s.root / "target"))
        ran = s.run(cmd)
        new = new_pane(ran.out)
        assert new not in ("", "w0:p1", sup), ran.out
        report(s, env, "hello")
        assert reached(d, "hello") == [new], prompts(d)
        old = json.loads((d / "agents.json").read_text())["w0:p1"]["name"]
        show(f"supervisor {sup}: --parent before the replace reached w0:p1")
        show(f"--replace: {ran.out}; w0:p1 now {old}")
        show(f"supervisor {sup}: herdr-say --parent hello reached {new} only, not w0:p1")
    finally:
        for p in procs:
            p.kill()


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(
        relaunch_busy,
        relaunch_short_wait,
        relaunch_own_scope,
        relaunch_own_scope_in_run,
        resume_same_session,
        replace_outgoing,
        replace_none,
        relaunch_report,
        replace_report,
    )
