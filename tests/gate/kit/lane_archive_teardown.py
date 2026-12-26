"""The scenarios of tests/gate/kit/test_lane_archive_teardown.py (its items), this file their
command (testkit.main): scripts/octo-feather-lane archive on a merged lane (issue 1134;
issue-lifecycle #gates-main-moved, #acceptance-archive-tears-down; comms #transport-close-space,
#acceptance-close-message, #acceptance-shared-supervisor-kept), offline, in
tests/gate/kit/lane_merge.py's world (PR #7 of lane gh7,
parent issue 70 with sub-issue 71, lane gh8 open, the kit install and the director's checkout of
o/r), with testkit.reflector's reflection world (each reflector finding no gap, the director's
pane w9:p99 in director.toml) and these on top: lane gh7's branch gh70 (`lane-key gh70`) at the
base, pushed to origin, checked out in worktree wt, where the supervisor runs the archive; PR #9
open based on gh70; Herdr's agents (the testkit's Herdr stand-in under the kit's own herdr-close
and herdr-say) the director, gh7's supervisor zt1:p1 alone in its space and gh8's zt2:p1, each
idle; the testkit's systemd stand-in (testkit/systemd.py) as systemd-run and systemctl, its calls
and each unit's end in a log. Each command runs with gh7's supervisor's environment (lane_merge.py's
SUPERVISOR), herdr-say's up-chain guard active, as in that supervisor's pane (#1249); the teardown
unit inherits it. Space ids `zt*`, which no real Herdr gives.

The demo's commands and output are printed: the merge, the archive, the teardown unit's lines
and the director's one message, `post-merge --lane gh7`.

archive_tears_down runs instead in the gh1255 remerge's real case (testkit.realcase REMERGE):
lane A's merge then its `archive <A>`, gh answering only from their recorded tapes
(testkit/recordings/lane-merge-remerge.json, then lane-archive-remerge.json), lane A's worktree on
its branch <A> at the PR's recorded head, the systemd stand-in as above; every expected value the
tapes' recorded answer (#1267, #1266). no_main_ci runs likewise in #1638's real case
(testkit.realcase NO_CI, its four tapes).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

from herdr_messaging import ASSETS, agent, lines
from lane_merge import DIRECTOR, STEPS, SUPERVISOR, World
from lane_post_merge import run1
from testkit import HERE, Scratch, detached, kit, main, reflector, routine, systemd_run
from testkit.own_box import boxed, seeing
from testkit.realcase import (
    NO_CI,
    NO_CI_TAPES,
    REALCASE,
    REMERGE,
    REMERGE_TAPES,
    RealCase,
    merged_view,
    recorded,
    recordings,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from testkit import Ran

PRIOR = "realcase-prior-1491"  # the realcase's prior reads, as testkit/recordings names them
UNIT = "octo-feather-teardown-gh7"


def asked_archive(asked: list[str], tape: str) -> None:
    """ASKED, gh's calls since the merge, are the recorded archive's TAPE, and among them the
    director reflection's report's prior reads (issue 1491), each once, in order."""
    prior = [str(x["request"]) for x in recordings(PRIOR)]
    archive = [str(x["request"]) for x in recordings(tape)]
    got = [x for x in asked if x not in prior]
    assert got == archive, f"gh calls, want the recorded archive's: {asked}"
    assert [x for x in asked if x in prior] == prior, f"the report's prior reads: {asked}"


def systemd(s: Scratch) -> Path:
    """The testkit's systemd stand-in as S's systemd-run (systemctl: testkit FAKES): its log."""
    return systemd_run(s)


def text(p: Path) -> str:
    return p.read_text() if p.exists() else ""


def ended(log: Path, unit: str) -> None:
    """Waits for UNIT's end in the systemd stand-in's LOG (logged after its stop hook ran)."""
    end = time.monotonic() + 120
    while f"unit {unit} ended" not in text(log):
        assert time.monotonic() < end, f"unit never ended: {text(log)}"
        time.sleep(0.2)


class Lane:
    """World plus the reflection world, gh7's worktree on gh70, PR #9, the systemd stand-in."""

    def __init__(self, s: Scratch) -> None:
        self.w = w = World(s)
        self.s, self.t = s, w.lane.target
        (w.herdr / "agents.json").unlink()
        w.herdr.rmdir()
        aside = w.st.with_name("lanes-aside")
        w.lanes.rename(aside)
        w.st.rmdir()
        reflector(s)  # its state dir and Herdr world World's own, FAKE_HERDR as World's
        s.env |= SUPERVISOR  # the pane reflector clears: the archive runs in gh7's supervisor's
        aside.rename(w.lanes)
        world = json.loads((w.herdr / "agents.json").read_text())
        world[DIRECTOR]["agent_status"] = "idle"
        world |= {p: agent(p, n, "idle") for p, n in (("zt1:p1", "gh7"), ("zt2:p1", "gh8"))}
        (w.herdr / "agents.json").write_text(json.dumps(world))
        self.wt = s.root / "wt"
        s.git(self.t, "branch", "gh70", w.lane.b)
        s.git(self.t, "push", "-q", "origin", "gh70")
        s.git(self.t, "worktree", "add", "-q", str(self.wt), "gh70")
        s.gh.put(
            9,
            {
                "number": 9,
                "state": "OPEN",
                "baseRefName": "gh70",
                "url": "https://github.com/o/r/pull/9",
            },
        )
        self.syslog = systemd(s)
        self.records = w.st / "post-merge"

    def run(self, want: int, *args: str, cwd: str = "", **env: str) -> Ran:
        """octo-feather-lane ARGS from the worktree (or the director's checkout, CWD "t")."""
        r = self.s.run(
            [self.w.lane_cmd, *args],
            want=want,
            cwd=self.t if cwd == "t" else self.wt,
            env={"PATH": self.w.path, **env},
        )
        r = detached(self.s, args, r)
        said = f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}\n{r.err}"
        sys.stdout.write(said.rstrip() + "\n")
        return r

    def merged(self, want: int = 0) -> None:
        self.run(want, "merge", "7", self.w.h, "--repo", "o/r", cwd="t")

    def unit(self) -> str:
        """The unit's line `post-merge --lane gh7` shows, its end after `ended `; "" with none."""
        cmd = [self.w.lane_cmd, "post-merge", "--lane", "gh7"]
        out = self.s.run(cmd, cwd=self.t, env={"PATH": self.w.path}).out
        head = f"teardown unit {UNIT} "
        return next((x for x in out.split("\n") if x.startswith(head)), "")

    def ended(self) -> str:
        """The teardown unit's end, waited for (the stand-in logs it after its stop hook ran):
        its line `post-merge --lane gh7` shows then; the unit's lines printed."""
        ended(self.syslog, UNIT)
        out = self.text(self.records / "gh7.teardown.log")
        sys.stdout.write(f"# the teardown unit's lines ({UNIT})\n{out}")
        return self.unit()

    def wait_record_unit(self) -> str:
        """The unit's line once `post-merge --lane gh7` shows its end and the unit's lines its
        message (the fallback logs to no systemd log)."""
        end = time.monotonic() + 120
        while True:
            unit = self.unit()
            if ", ended " in unit and "director " in self.text(self.records / "gh7.teardown.log"):
                return unit
            assert time.monotonic() < end, f"unit never ended: {unit}"
            time.sleep(0.2)

    @staticmethod
    def text(p: Path) -> str:
        return text(p)

    def said(self) -> list[str]:
        """Each message Herdr delivered to the director."""
        return [
            x.split("\t", 1)[1] for x in lines(self.w.herdr / "prompts") if x.startswith(DIRECTOR)
        ]

    def herdr_log(self) -> list[str]:
        return lines(self.w.herdr / "log")

    def tree(self) -> list[str]:
        return sorted(str(p.relative_to(self.w.st)) for p in self.w.lanes.rglob("*"))

    def branch(self, where: str) -> bool:
        git = ["git", "-C", str(self.t), "rev-parse", "-q", "--verify"]
        ref = "refs/heads/gh70" if where == "local" else "refs/remotes/origin/gh70"
        if where == "origin":
            git = [
                "git",
                "--git-dir",
                str(self.s.root / "origin.git"),
                "rev-parse",
                "-q",
                "--verify",
            ]
            ref = "refs/heads/gh70"
        return subprocess.run([*git, ref], capture_output=True, check=False).returncode == 0


def torn_down(lane: Lane, how: str) -> None:
    """What every teardown that ended ok shows, after `merge 7 H --repo o/r` (steps 1-6 ok) and
    the supervisor's `archive gh7` from its worktree: the unit closed the lane's own space (zt1,
    never zt2 or the director's), removed the worktree and branch gh70 (local and origin),
    retargeted PR #9; then the director got one message, after the space closed and the worktree
    is gone, carrying every close-report item: the routine's summary, the tickets done (parent 70
    alone: PR #7's head integrated no worker branch), what is left open and where (sub-issue 71,
    not shipped, and PR #9), the reflections' finding counts, the correction lanes, what is
    left on disk on purpose (nothing), the teardown line. `post-merge --lane gh7` shows step 8 ok,
    the unit's success (started HOW) and the end told."""
    t = lane
    assert not t.wt.exists(), "worktree kept"
    assert not t.branch("local"), "local branch gh70 kept"
    assert not t.branch("origin"), "branch gh70 kept on origin"
    log = t.herdr_log()
    closes = [x for x in log if x.startswith(("workspace close", "tab close"))]
    assert closes == ["workspace close zt1"], f"closed: {closes}"
    said = t.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == 1, f"director got {len(said)} messages: {said}"
    msg = said[0]
    prompt = next(i for i, x in enumerate(log) if x.startswith(f"agent prompt {DIRECTOR}"))
    assert log.index("workspace close zt1") < prompt, "message before the workspace closed"
    assert lines(t.w.herdr / "watched")[-1] == "no", "message sent while the worktree was there"
    ok = "; ".join(
        f"step {n} {x} {'skipped' if n == 5 else 'ok'}"  # step 5's word is the map's
        for n, x in enumerate(
            (
                "merged",
                "main CI",
                "kit refresh",
                "checkout",
                "coverage map",
                "stale agents",
                "tell supervisors",
                "teardown",
            ),
            1,
        )
    )
    items = (
        f"lane gh7 closed: PR #7 merged as {t.w.lane.m[:12]}; post-merge {ok}",
        "tickets done: 70",  # PR #7's head integrated no worker branch: 71 not shipped (#1564)
        (
            "left open: sub-issue 71 open (https://github.com/o/r/issues/71); "
            "PR #9 based on gh70 at the archive (https://github.com/o/r/pull/9)"
        ),
        "reflection findings: lane gh7: 0 findings; director: 0 findings",
        "correction lanes: none filed or commented",
        "left on disk on purpose: nothing",
        (
            f"teardown: space zt1 closed; worktree {t.wt} removed (0 mise config links into it "
            "pruned); PR #9 retargeted from gh70 to main; local branch gh70 deleted; remote branch "
            "gh70 deleted from origin"
        ),
    )
    assert msg.split(" | ") == list(items), f"message: {msg}"
    shown = t.run(0, "post-merge", "--lane", "gh7", cwd="t").out.split("\n")
    assert any(x.startswith("step 8 teardown: ok at ") for x in shown), shown
    unit = f"teardown unit {UNIT} ({how}): started "
    assert any(x.startswith(unit) and x.endswith(": success (exited 0)") for x in shown), shown
    assert shown[-1] == "director told: end", shown


def archive_tears_down(s: Scratch) -> None:
    """issue-lifecycle#acceptance-archive-tears-down, comms#acceptance-close-message (the ticket's
    demo) on the gh1255 remerge's real case (testkit.realcase REMERGE, both tapes): after
    supervisor A's `merge N <head> --repo REALCASE` (steps 1-7 ok), its `archive A` from its
    worktree asks gh exactly the recorded archive's calls, in its order (its ticket read of
    parent P, the tracker key of lane key A, and its sub-issue; the teardown unit's PR list last),
    archives the lane, runs no step of the routine again, starts one transient unit through
    systemd-run (octo-feather-teardown-A, its runtime limit, its stop hook, cwd the
    director's checkout) and exits. The unit closes the lane's own space (zt1, never zt2 or the
    director's), removes the worktree and the local branch A (never pushed: already gone from
    origin); then the director gets one message, after the space closed and the worktree is
    gone, carrying every close-report item: the routine's summary, the tickets done (the
    recorded parent's sub-issues, then the parent), left open nothing (the recorded PR list
    empty), the reflections' finding counts, the correction lanes, what is left on disk on
    purpose (nothing), the teardown line. Nothing else reached the director: no director command
    ran. `post-merge --lane A` shows step 8 ok, the unit's success and the end told. The
    retarget of a PR left open, and a branch deleted from origin: torn_down (no_manager's,
    test_lane_archive_teardown_no_manager)."""
    # The director reflection's report also reads the realcase's prior counts (issue 1491).
    w = RealCase(s, *REMERGE_TAPES, PRIOR, case=REMERGE)
    n, a, p = REMERGE.pr, REMERGE.lane, int(REMERGE.lane[2:])
    unit = f"octo-feather-teardown-{a}"
    merge_tape, archive_tape = REMERGE_TAPES
    pr = f"pr view {n} --json state,headRefOid -R {REALCASE}"
    head = json.loads(recorded(merge_tape, pr))
    view = f"issue view {p} --json number,title,body,state,url,parent,subIssues,blockedBy"
    parent = json.loads(recorded(archive_tape, view))  # the archive's ticket read
    kids = [x["number"] for x in parent["subIssues"]["nodes"]]
    open_ = f"pr list --base {a} --state open --json number,url -R {REALCASE}"
    assert json.loads(recorded(archive_tape, open_)) == [], "the recorded archive left a PR open"
    wt = s.root / "wt"
    s.git(w.checkout, "worktree", "add", "-q", "-b", a, str(wt), head["headRefOid"])
    syslog = systemd(s)
    routine(s, w.lane("merge", str(n), head["headRefOid"][:12], "--repo", REALCASE).out)
    merged = len(s.gh.log())
    (w.herdr / "prompt-watch").write_text(str(wt))
    r = w.lane("archive", a, cwd=wt)
    assert f"archived: {w.lanes}/archive/{a}.toml sha256=" in r.out, r.out
    assert not [x for x in r.out.split("\n") if x.startswith("step ")], f"routine rerun: {r.out}"
    assert r.out.split("\n")[-1].startswith(
        f"teardown: started unit {unit} (systemd-run --user, cwd {w.checkout}, "
    ), r.out
    ended(syslog, unit)
    sys.stdout.write(text(w.top / "post-merge" / f"{a}.teardown.log"))
    calls = [x for x in text(syslog).splitlines() if x.startswith("systemd-run") and unit in x]
    assert len(calls) == 1, calls
    for part in (
        f"--unit={unit}",
        f"--working-directory={w.checkout}",
        "RuntimeMaxSec=900",
        "ExecStopPost=",
    ):
        assert part in calls[0], f"{part}: {calls[0]}"
    asked_archive(s.gh.log()[merged:], archive_tape)
    assert not wt.exists(), "worktree kept"
    branch = ["rev-parse", "-q", "--verify", f"refs/heads/{a}"]
    for repo in (w.checkout, w.origin):  # gone: rev-parse finds no such ref, exit 1
        s.run(["git", "-C", str(repo), *branch], want=1)
    log = lines(w.herdr / "log")
    closes = [x for x in log if x.startswith(("workspace close", "tab close"))]
    assert closes == ["workspace close zt1"], f"closed: {closes}"
    said = [x.split("\t", 1)[1] for x in w.told() if x.startswith(f"{DIRECTOR}\t")]
    assert len(said) == 1, f"director got {len(said)} messages: {said}"
    prompt = next(i for i, x in enumerate(log) if x.startswith(f"agent prompt {DIRECTOR}"))
    assert log.index("workspace close zt1") < prompt, "message before the workspace closed"
    assert lines(w.herdr / "watched")[-1] == "no", "message sent while the worktree was there"
    ok = "; ".join(  # step 5's word is the map's
        f"step {n} {x} {'skipped' if n == 5 else 'ok'}" for n, x in enumerate(STEPS, 1)
    )
    items = (
        f"lane {a} closed: PR #{n} merged as {w.merge[:12]}; post-merge {ok}",
        f"tickets done: {', '.join(str(k) for k in [*kids, parent['number']])}",
        "left open: nothing",
        f"reflection findings: lane {a}: 0 findings; director: 0 findings",
        "correction lanes: none filed or commented",
        "left on disk on purpose: nothing",
        (
            f"teardown: space zt1 closed; worktree {wt} removed (0 mise config links into it "
            f"pruned); no open PR based on {a}; local branch {a} deleted; remote branch {a} "
            "already deleted from origin"
        ),
    )
    assert said[0].split(" | ") == list(items), f"message: {said[0]}"
    shown = w.lane("post-merge", "--lane", a).out.split("\n")
    assert any(x.startswith("step 8 teardown: ok at ") for x in shown), shown
    started = f"teardown unit {unit} (systemd-run --user): started "
    assert any(x.startswith(started) and x.endswith(": success (exited 0)") for x in shown), shown
    assert shown[-1] == "director told: end", shown


def shared_supervisor_kept(s: Scratch) -> None:
    """comms#acceptance-shared-supervisor-kept (#892): lanes gh7 and gh8 open, both records naming
    supervisor zt1:p1, which works in gh7's worktree (Herdr's agent cwd). gh7 merges: step 7
    sends nothing to zt1:p1, the merging supervisor (mid-turn, a send to it would time out),
    listing gh8 told as its lane. Then its supervisor archives it: the teardown unit closes no
    space or tab (zt1:p1's tab stays open), keeps gh7's worktree and its branch gh70 (zt1:p1
    works in it), gh8's record is byte for byte unchanged, and the director's one message names
    the tab kept with gh8, the lane holding it, and the worktree kept with that pane, among what
    is left on disk on purpose; PR #9 retargeted as when not shared. gh7's log names the kept
    supervisor's own parked session: its scratch root stays (comms #transport-close-space)."""
    t = Lane(s)
    sup = agent_root(s, t.w.lanes / "gh7.handoffs.jsonl", "sup1", "zt1:p1")
    t.w.record("gh8", "zt1:p1", "gh80", None)
    world = json.loads((t.w.herdr / "agents.json").read_text())
    world["zt1:p1"]["cwd"] = str(t.wt)
    (t.w.herdr / "agents.json").write_text(json.dumps(world))
    gh8 = t.w.lanes / "gh8.toml"
    before = gh8.read_bytes()
    r = t.run(0, "merge", "7", t.w.h, "--repo", "o/r", cwd="t")
    s6 = next(x for x in r.out.split("\n") if x.startswith("step 7 tell supervisors: "))
    assert "; told: gh8 zt1:p1 (the merging supervisor); " in s6, s6
    sent = [x for x in lines(t.w.herdr / "prompts") if x.startswith("zt1:p1\t")]
    assert not sent, f"sent to the merging supervisor: {sent}"
    t.run(0, "archive", "gh7")
    t.ended()
    closes = [x for x in t.herdr_log() if x.startswith(("workspace close", "tab close"))]
    assert not closes, f"closed: {closes}"
    assert gh8.read_bytes() == before, "gh8's record changed"
    assert t.wt.is_dir(), "worktree removed under its kept supervisor"
    assert t.branch("local"), "branch gh70 deleted under its kept worktree"
    assert sup.is_dir(), "kept supervisor's scratch root removed"
    said = t.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == 1, f"director got {len(said)} messages: {said}"
    kept = (
        f"kept: supervisor zt1:p1 (tab zt1:t1) still supervises gh8; kept: worktree {t.wt}: "
        f"zt1:p1 works in it; kept: local branch gh70: checked out in kept worktree {t.wt}"
    )
    teardown = (
        f"kept: supervisor zt1:p1 (tab zt1:t1) still supervises gh8; kept: worktree {t.wt}: "
        "zt1:p1 works in it; PR #9 retargeted from gh70 to main; kept: local branch gh70: "
        f"checked out in kept worktree {t.wt}; remote branch gh70 deleted from origin"
    )
    items = said[0].split(" | ")
    assert items[-2:] == [f"left on disk on purpose: {kept}", f"teardown: {teardown}"], said[0]


def agent_root(s: Scratch, log: Path, session: str, pane: str, mib: int = 1) -> Path:
    """A parked agent's scratch root (octo-feather-scratch agent, then park) holding MIB MiB,
    its spawn and parked lines appended to hand-off LOG."""
    scratch = kit("octo-feather-scratch")
    root = Path(s.run([scratch, "agent", session, "--pane", pane]).out)
    (root / "copy").write_bytes(b"\0" * mib * 1024 * 1024)
    s.run([scratch, "park", session])
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as f:
        for kind in ("spawn", "parked"):
            line = {"at": "2026-12-25T00:00:00Z", "kind": kind, "name": f"implementer-{session}"}
            line |= {"role": "implementer", "pane": pane, "session": session}
            f.write(json.dumps(line) + "\n")
    return root


class Merged:
    """The gh1255 remerge's real case (testkit.realcase REMERGE, both tapes, PRIOR) as
    archive_tears_down stands it: lane A's worktree on its branch at the PR's recorded head, the
    systemd stand-in; `merge` of PR N run (steps 1-7 ok) once LOGS, run first, wrote its lines.
    SEES: its kit copy's octo-feather-scratch a seeing one (testkit.own_box seeing; the scenario
    run in_own_box); else as it is, blind in in_own_box's box."""

    def __init__(self, s: Scratch, logs: Callable[[RealCase], None], *, sees: bool = True) -> None:
        self.w = w = RealCase(s, *REMERGE_TAPES, PRIOR, case=REMERGE)
        if sees:
            seeing(Path(w.lane_cmd).parents[1])
        self.a, self.b, self.unit = (
            REMERGE.lane,
            REMERGE.other,
            f"octo-feather-teardown-{REMERGE.lane}",
        )
        merge_tape = REMERGE_TAPES[0]
        pr = f"pr view {REMERGE.pr} --json state,headRefOid -R {REALCASE}"
        self.head = json.loads(recorded(merge_tape, pr))["headRefOid"]
        self.wt = s.root / "wt"
        s.git(w.checkout, "worktree", "add", "-q", "-b", self.a, str(self.wt), self.head)
        self.syslog = systemd(s)
        logs(w)
        routine(s, w.lane("merge", str(REMERGE.pr), self.head[:12], "--repo", REALCASE).out)

    def archive(self) -> None:
        """`archive A` from its worktree, its teardown unit waited for, its lines printed."""
        self.w.lane("archive", self.a, cwd=self.wt)
        ended(self.syslog, self.unit)
        sys.stdout.write(text(self.w.top / "post-merge" / f"{self.a}.teardown.log"))

    def said(self) -> list[str]:
        return [x.split("\t", 1)[1] for x in self.w.told() if x.startswith(f"{DIRECTOR}\t")]


def teardown_scratch(s: Scratch) -> None:
    """comms#acceptance-teardown-scratch, #transport-close-space, on the gh1255 remerge's real case
    (Merged): merged lane A's log names two parked workers (zt1:p2, zt1:p3, 1 MiB each), a closed
    reviewer whose root is gone, and a worker whose root a live process works in; open lane B's
    log names its parked worker zt2:p2; another Herdr session's state dir has a lane A too, whose
    parked agent's pane id is zt1:p2 as well. Supervisor A's `archive A`: the two parked workers'
    roots gone, the director's one message saying `2 removed` and their size, the root in use
    kept and named with its reason among what is left on disk on purpose, the teardown ok; B's
    and the other session's roots still there, `octo-feather-scratch list` naming them."""
    gone: list[Path] = []
    stay: list[Path] = []
    busy: list[Path] = []

    def logs(w: RealCase) -> None:
        a, b = REMERGE.lane, REMERGE.other
        mine = w.lanes / f"{a}.handoffs.jsonl"
        gone.extend(
            agent_root(s, mine, sid, p) for sid, p in (("w7a", "zt1:p2"), ("w7b", "zt1:p3"))
        )
        with mine.open("a") as f:
            f.write(json.dumps({"kind": "close", "pane": "zt1:p4", "session": "r7"}) + "\n")
        busy.append(agent_root(s, mine, "w7c", "zt1:p5"))
        other = w.top / "sessions" / "other" / "lanes" / f"{a}.handoffs.jsonl"
        stay.append(agent_root(s, w.lanes / f"{b}.handoffs.jsonl", "w8", "zt2:p2"))
        stay.append(agent_root(s, other, "x9", "zt1:p2"))

    m = Merged(s, logs)
    (m.w.herdr / "prompt-watch").write_text(str(m.wt))
    user = subprocess.Popen(["sleep", "600"], cwd=busy[0], start_new_session=True)  # noqa: S607
    try:
        m.archive()
    finally:
        user.kill()
        user.wait()
    listed = s.run([kit("octo-feather-scratch"), "list"]).out
    sys.stdout.write(f"$ octo-feather-scratch list\n{listed}\n")
    assert not [x for x in gone if x.exists()], f"merged lane's roots kept: {listed}"
    assert busy[0].is_dir(), "root in use removed"
    for x in stay:
        assert x.is_dir(), f"{x} removed: {listed}"
        assert str(x) in listed, listed
    assert not m.wt.exists(), "worktree kept"
    said = m.said()
    assert len(said) == 1, said
    items = said[0].split(" | ")
    left = next(x for x in items if x.startswith("left on disk on purpose: "))
    assert f"kept: scratch root {busy[0]} (session w7c): in use (pid {user.pid} " in left, left
    teardown = items[-1]
    want = rf"scratch roots of lane {m.a}'s agents: 2 removed \(2\.\d MB\)"
    assert re.search(want, teardown), teardown
    shown = m.w.lane("post-merge", "--lane", m.a).out.split("\n")
    assert any(x.startswith("step 8 teardown: ok at ") for x in shown), shown


def teardown_scratch_rerun(s: Scratch) -> None:
    """comms#acceptance-teardown-scratch on the gh1255 remerge's real case (Merged): the teardown
    stops after removing lane A's parked worker's root (its worktree dirty), the director told
    the stop naming `1 removed`; the worktree cleaned, the rerun the stop names ends ok, its
    teardown line saying the roots are already removed."""
    roots: list[Path] = []
    m = Merged(
        s,
        lambda w: roots.append(
            agent_root(s, w.lanes / f"{REMERGE.lane}.handoffs.jsonl", "w7a", "zt1:p2")
        ),
    )
    (m.wt / "stray").write_text("x\n")
    m.archive()
    assert not roots[0].exists(), "root kept"
    said = m.said()
    assert len(said) == 1, said
    assert f"scratch roots of lane {m.a}'s agents: 1 removed (1.0 MB)" in said[0], said
    (m.wt / "stray").unlink()
    cmd = ["post-merge", str(REMERGE.pr), m.head, "--lane", m.a, "--repo", REALCASE]
    r = m.w.lane(*cmd)
    s8 = next(x for x in r.out.split("\n") if x.startswith("step 8 teardown: "))
    assert s8.startswith("step 8 teardown: ok: "), s8
    assert f"; scratch roots of lane {m.a}'s agents already removed; " in s8, s8
    assert not m.wt.exists(), "worktree kept"


def teardown_scratch_blind(s: Scratch) -> None:
    """comms#transport-close-space, #acceptance-teardown-scratch: run in_own_box without the seeing
    stand-in, the teardown's scan is blind (a user namespace of its own): lane A's parked worker's
    root is kept, named with the blind reason among what is left on disk on purpose, and the
    teardown ends ok, the director told once."""
    roots: list[Path] = []
    m = Merged(
        s,
        lambda w: roots.append(
            agent_root(s, w.lanes / f"{REMERGE.lane}.handoffs.jsonl", "w7a", "zt1:p2")
        ),
        sees=False,
    )
    (m.w.herdr / "prompt-watch").write_text(str(m.wt))
    m.archive()
    assert roots[0].is_dir(), "root removed by a blind scan"
    said = m.said()
    assert len(said) == 1, said
    items = said[0].split(" | ")
    left = next(x for x in items if x.startswith("left on disk on purpose: "))
    want = (
        f"kept: scratch root {roots[0]} (session w7a): the /proc scan is blind, in a user namespace"
    )
    assert want in left, left
    shown = m.w.lane("post-merge", "--lane", m.a).out.split("\n")
    assert any(x.startswith("step 8 teardown: ok at ") for x in shown), shown


def teardown_scratch_damaged(s: Scratch) -> None:
    """comms#acceptance-teardown-scratch on the gh1255 remerge's real case (Merged): lane A's log
    names its parked worker w7a, and open lane B's log names it too on a line cut short (no JSON
    object): the teardown removes none of A's agents' roots, w7a's kept, B's log named unread in
    the director's one message, and the teardown ends ok."""
    roots: list[Path] = []

    def logs(w: RealCase) -> None:
        roots.append(agent_root(s, w.lanes / f"{REMERGE.lane}.handoffs.jsonl", "w7a", "zt1:p2"))
        got = {"at": "2026-12-25T00:00:00Z", "kind": "spawn", "pane": "zt1:p2", "session": "w7a"}
        with (w.lanes / f"{REMERGE.other}.handoffs.jsonl").open("a") as f:
            f.write(json.dumps(got)[:-10] + "\n")

    m = Merged(s, logs)
    (m.w.herdr / "prompt-watch").write_text(str(m.wt))
    m.archive()
    assert roots[0].is_dir(), "root an open lane's damaged log names removed"
    said = m.said()
    assert len(said) == 1, said
    other = m.w.lanes / f"{m.b}.handoffs.jsonl"
    want = f"kept: scratch roots of lane {m.a}'s agents: a hand-off log unread ({other} line 1: "
    assert want in said[0], said
    shown = m.w.lane("post-merge", "--lane", m.a).out.split("\n")
    assert any(x.startswith("step 8 teardown: ok at ") for x in shown), shown


def in_own_box(s: Scratch, name: str) -> None:
    """Scenario NAME run in a box of its own (testkit.own_box boxed): a fresh /proc holding only
    its processes."""
    del s
    boxed(__file__, name)


def no_manager(s: Scratch) -> None:
    """No systemd user manager answers (macOS): the archive starts the teardown in its own
    session instead, under the same runtime limit, never through systemd-run; it ends as with a
    unit, the director told once, its end recorded."""
    t = Lane(s)
    t.merged()
    (t.w.herdr / "prompt-watch").write_text(str(t.wt))
    r = t.run(0, "archive", "gh7", FAKE_SYSTEMD_OFFLINE="1")
    assert f"teardown: started unit {UNIT} (start_new_session, " in r.out, r.out
    t.wait_record_unit()
    assert not [x for x in t.text(t.syslog).splitlines() if f"--unit={UNIT}" in x], (
        "systemd-run ran"
    )
    torn_down(t, "start_new_session")


def archive_waits(s: Scratch) -> None:
    """The director's checkout dirty: the merge stops at step 3 (the director told once). The
    archive runs the routine itself, which stops at step 3 again: refused naming the stop, exit 1,
    every lane file in place, no unit started, the director not told again. Cleaned, the archive
    runs steps 3-6 itself, archives and starts the unit; one more message, the end."""
    t = Lane(s)
    (t.t / "a").write_text("mine\n")
    t.merged()
    assert len(t.said()) == 1, t.said()
    assert "step 3 kit refresh stopped: checkout " in t.said()[0], t.said()
    before = t.tree()
    r = t.run(1, "archive", "gh7")
    assert "archive waits: step 3 kit refresh stopped: checkout " in r.err, r.err
    assert "nothing archived" in r.err, r.err
    assert t.tree() == before, "a lane file moved"
    assert "director already told" in r.out, r.out
    assert len(t.said()) == 1, t.said()
    assert f"--unit={UNIT}" not in t.text(t.syslog), "unit started"
    (t.t / "a").write_text("")
    r = t.run(0, "archive", "gh7")
    assert any(x.startswith("step 3 kit refresh: ok: ") for x in r.out.split("\n")), r.out
    assert t.w.lane.head() == t.w.lane.m, "install not refreshed"
    t.ended()
    said = t.said()
    assert len(said) == 2, said
    assert said[1].startswith("lane gh7 closed: PR #7 "), said


def red_main(s: Scratch) -> None:
    """issue-lifecycle#acceptance-red-main-stops (the ticket's demo): the merge commit's push run
    fails: `merge --repo o/r` stops at step 2 naming the run, the director told once, the rerun
    command it names keeping `--repo o/r` (#1172), the kit install unmoved.
    `archive` reruns step 2: refused, `archive waits: step 2 main CI stopped: ...`, every lane file
    in place, no unit, the director not told again; the same with a later push run on main
    containing the merge still red. Once gh lists a later green push run of that workflow
    containing the merge, `archive` passes steps 2-7 (step 2 naming the red run and the green
    one), archives and starts the teardown; the director's next message is the end."""
    t = Lane(s)
    m = t.w.lane.m
    m12 = m[:12]
    s.gh.store("run/11.json", run1("check", "completed", "failure", 11, m))
    t.merged()
    stop = f"main CI red on {m12}: check failure https://github.com/o/r/actions/runs/11"
    said = t.said()
    assert len(said) == 1, said
    assert f"step 2 main CI stopped: {stop}" in said[0], said
    rerun = f"rerun `octo-feather-lane post-merge 7 {t.w.h} --lane gh7 --repo o/r`"
    assert rerun in said[0], said
    assert t.w.lane.head() == t.w.lane.b, "kit install moved"
    before = t.tree()
    sa, sb = "a" * 40, "b" * 40
    for sha, status in ((sa, "ahead"), (sb, "ahead")):
        s.gh.store(f"api/repos/o/r/compare/{m}...{sha}.json", {"status": status})
    for later in ((), (run1("check", "completed", "failure", 12, sa),)):
        for x in later:
            s.gh.store(f"run/{x['databaseId']}.json", x)
        r = t.run(1, "archive", "gh7")
        assert f"archive waits: step 2 main CI stopped: {stop}" in r.err, r.err
        assert "nothing archived" in r.err, r.err
        assert "director already told" in r.out, r.out
        assert t.tree() == before, "a lane file moved"
        assert len(t.said()) == 1, t.said()
        assert t.w.lane.head() == t.w.lane.b, "kit install moved"
        assert f"--unit={UNIT}" not in t.text(t.syslog), "unit started"
    s.gh.store("run/13.json", run1("check", "completed", "success", 13, sb))
    r = t.run(0, "archive", "gh7")
    green = (
        f"step 2 main CI: ok: {stop.replace(' failure', '')}, green since in "
        f"https://github.com/o/r/actions/runs/13 on {sb[:12]} (contains {m12})"
    )
    assert green in r.out.split("\n"), r.out
    steps = ("kit refresh", "checkout", "coverage map", "stale agents", "tell supervisors")
    for n, name in enumerate(steps, 3):
        word = "skipped" if n == 5 else "ok"  # step 5's word is the map's
        assert any(x.startswith(f"step {n} {name}: {word}: ") for x in r.out.split("\n")), r.out
    assert f"archived: {t.w.lanes}/archive/gh7.toml sha256=" in r.out, r.out
    assert r.out.split("\n")[-1].startswith(f"teardown: started unit {UNIT} "), r.out
    assert t.w.lane.head() == m, "install not refreshed"
    t.ended()
    said = t.said()
    assert len(said) == 2, said
    assert said[1].startswith("lane gh7 closed: PR #7 "), said


def no_main_ci(s: Scratch) -> None:
    """issue-lifecycle#acceptance-no-main-ci-run (the ticket's demo, #1638) on #1638's real case
    (testkit.realcase NO_CI, its four tapes; evidence/2026-12-09-gh1638-no-main-ci-run.md): PR #97
    merged into gh1638-base as 081aa5d7 and GitHub started no push run on it. Supervisor A's
    `post-merge 97 <head> --lane gh95 --repo REALCASE --wait 0` (the routine `merge` runs after
    its `gh pr merge`; the PR merged on GitHub outside the run, as in #1629, since a tape records
    reads only) stops at step 2 naming the missing run and its workflow check.yml, the director
    told once. `archive gh95` (its routine's wait 300 s, spent: no wait) reruns step 2: refused,
    `archive waits: step 2 main CI stopped: ...` with that same line, every lane file in place, no
    unit, the director not told again; so while gh lists only the base's older push run (not
    containing the merge), then also a later red one containing it. Once gh lists a later green
    push run containing the merge,
    `archive` passes step 2 naming it, then steps 3-7, archives and starts the teardown; the
    director's next message is the end. gh is asked exactly the tapes' calls, in order."""
    w = RealCase(s, *NO_CI_TAPES, case=NO_CI)
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"  # every run list read now: one tape call per read
    n, a = NO_CI.pr, NO_CI.lane
    unit = f"octo-feather-teardown-{a}"
    head = json.loads(recorded(NO_CI.tape, merged_view(n)))["headRefOid"]
    m12, wt = w.merge[:12], s.root / "wt"
    s.git(w.checkout, "worktree", "add", "-q", "-b", a, str(wt), head)
    syslog = systemd(s)
    w.lane("post-merge", str(n), head[:12], "--lane", a, "--repo", REALCASE, "--wait", "0", want=1)
    stop = f"no push run on merge commit {m12} within 0s, its workflows .github/workflows/check.yml"
    said = [x.split("\t", 1)[1] for x in w.told() if x.startswith(f"{DIRECTOR}\t")]
    assert len(said) == 1, said
    assert f"step 2 main CI stopped: {stop}" in said[0], said
    lanes = sorted(str(p.relative_to(w.lanes)) for p in w.lanes.rglob("*"))
    for _ in range(2):  # none later, then a later red one
        r = w.lane("archive", a, cwd=wt, want=1)
        assert f"archive waits: step 2 main CI stopped: {stop}" in r.err, r.err
        assert "nothing archived" in r.err, r.err
        assert "director already told" in r.out, r.out
        assert sorted(str(p.relative_to(w.lanes)) for p in w.lanes.rglob("*")) == lanes
        assert len([x for x in w.told() if x.startswith(f"{DIRECTOR}\t")]) == 1, w.told()
        assert "systemd-run" not in text(syslog), "unit started"
    (w.herdr / "prompt-watch").write_text(str(wt))
    r = w.lane("archive", a, cwd=wt)
    green = (  # the green push's run, b2f6f29e's (the evidence file)
        f"step 2 main CI: ok: no push run on merge commit {m12}: check green since in "
        f"https://github.com/{REALCASE}/actions/runs/48203267609 on b2f6f29ef77c (contains {m12})"
    )
    assert green in r.out.split("\n"), r.out
    for k, name in enumerate(STEPS[2:7], 3):
        word = "skipped" if k == 5 else "ok"  # step 5's word is the map's
        assert any(x.startswith(f"step {k} {name}: {word}: ") for x in r.out.split("\n")), r.out
    assert f"archived: {w.lanes}/archive/{a}.toml sha256=" in r.out, r.out
    assert r.out.split("\n")[-1].startswith(f"teardown: started unit {unit} "), r.out
    ended(syslog, unit)
    sys.stdout.write(text(w.top / "post-merge" / f"{a}.teardown.log"))
    tape = [str(x["request"]) for t in NO_CI_TAPES for x in recordings(t)]
    assert s.gh.log() == tape, f"gh calls, want the tapes': {s.gh.log()}"
    said = [x.split("\t", 1)[1] for x in w.told() if x.startswith(f"{DIRECTOR}\t")]
    assert len(said) == 2, said
    assert said[1].startswith(f"lane {a} closed: PR #{n} merged as {m12}; "), said
    assert not wt.exists(), "worktree kept"


def director_unread(s: Scratch) -> None:
    """issue-lifecycle#acceptance-red-main-stops (#1172): a red main CI with director.toml
    unreadable: `merge`'s routine stops at step 2; its NOT-told line names director.toml unread and
    how to find the director's pane for the re-send, never pane `None`; nothing reached Herdr."""
    t = Lane(s)
    s.gh.store("run/11.json", run1("check", "completed", "failure", 11, t.w.lane.m))
    path = t.w.st / "director.toml"
    path.write_text("pane = [\n")
    r = t.run(0, "merge", "7", t.w.h, "--repo", "o/r", cwd="t")
    line = next((x for x in r.out.split("\n") if x.startswith("director NOT told: ")), "")
    assert line.startswith(f"director NOT told: {path} unread ("), r.out
    assert "None" not in line, line
    assert "re-send by hand: herdr-say DIRECTOR_PANE " in line, line
    assert f"DIRECTOR_PANE the director's Herdr pane id (`pane` in {path}" in line, line
    assert t.said() == [], t.said()


def watch_gh_gone(s: Scratch) -> None:
    """issue-lifecycle#acceptance-red-main-stops (#1172): the merge commit's push run in progress
    and gh gone right after step 2's first run list (every gh on PATH masked, a wrapper removing
    itself): `merge`'s routine shows `step 2 main CI: stopped: ...` naming gh, no traceback; the
    director told the stop once."""
    t = Lane(s)
    m = t.w.lane.m
    s.gh.store("run/11.json", run1("check", "in_progress", "", 11, m, completes="success"))
    s.without("gh")
    gone = s.root / "gone"
    gone.mkdir()
    gh = gone / "gh"
    gh.write_text(
        f'#!/bin/sh\ncase "$1 $2" in "run list") rm -f "$0";; esac\nexec "{HERE / "gh.py"}" "$@"\n'
    )
    gh.chmod(0o755)
    t.w.path = os.pathsep.join([str(gone), t.w.lane.path["rec"] + str(ASSETS), s.env["PATH"]])
    r = t.run(0, "merge", "7", t.w.h, "--repo", "o/r", cwd="t")
    assert not gh.exists(), "gh never gone"
    stop = "step 2 main CI: stopped: gh not on PATH: "
    assert any(x.startswith(stop) for x in r.out.split("\n")), r.out
    said = t.said()
    assert len(said) == 1, said
    assert "step 2 main CI stopped: gh not on PATH" in said[0], said


def unit_fails(s: Scratch, how: str = "fails") -> None:
    """A unit that fails (the worktree dirty: step 8 stops, the unit exits 1) or is killed at its
    runtime limit (`killed`): its end recorded by its stop hook, as `post-merge --lane gh7` shows;
    the director told the stop once: a failed routine tells it, and the stop hook, telling the
    same stop, sends nothing."""
    t = Lane(s)
    t.merged()
    env = {"FAKE_SYSTEMD_KILLED": "1"} if how == "killed" else {}
    if how == "fails":
        (t.wt / "stray").write_text("x\n")
    t.run(0, "archive", "gh7", **env)
    unit = t.ended()
    said = t.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == 1, said
    if how == "fails":
        assert unit.endswith(": exit-code (exited 1)"), unit
        log = t.text(t.records / "gh7.teardown.log")
        assert "director already told (step 8 teardown stopped: " in log, log
        assert said[0].startswith("post-merge gh7 PR #7 stopped: step 8 teardown stopped: "), said
        assert "not removed" in said[0], said
        assert t.wt.exists(), "dirty worktree removed"
    else:
        assert unit.endswith(": timeout (killed TERM)"), unit
        want = (
            f"post-merge gh7 PR #7 stopped: teardown unit {UNIT} ended timeout (killed TERM) before"
        )
        assert said[0].startswith(want), said
    assert unit.startswith(f"teardown unit {UNIT} (systemd-run --user): started "), unit
    shown = t.run(0, "post-merge", "--lane", "gh7", cwd="t").out.split("\n")
    assert len([x for x in shown if x.startswith("director told: ")]) == 1, shown


def unit_killed(s: Scratch) -> None:
    unit_fails(s, "killed")


def unit_start_fails(s: Scratch) -> None:
    """The teardown unit cannot start (systemd-run refuses it): the archive, its files moved,
    names it and exits 1; its end recorded as `start failed`; the director told that once."""
    t = Lane(s)
    t.merged()
    r = t.run(1, "archive", "gh7", FAKE_SYSTEMD_RUN_FAILS="1")
    assert f"archived: {t.w.lanes}/archive/gh7.toml sha256=" in r.out, r.out
    want = f"teardown: unit {UNIT} not started (systemd-run exit 1: Failed to start transient"
    assert want in r.out, r.out
    said = t.said()
    assert len(said) == 1, said
    assert "ended start failed (systemd-run exit 1: " in said[0], said
    assert ", ended " in t.unit(), t.unit()
    assert ": start failed (systemd-run exit 1: " in t.unit(), t.unit()


if __name__ == "__main__":
    main(
        archive_tears_down,
        no_manager,
        archive_waits,
        red_main,
        no_main_ci,
        director_unread,
        watch_gh_gone,
        unit_fails,
        unit_killed,
        unit_start_fails,
        shared_supervisor_kept,
        teardown_scratch,
        teardown_scratch_rerun,
        teardown_scratch_blind,
        teardown_scratch_damaged,
        in_own_box,
    )
