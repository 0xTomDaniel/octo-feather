"""The scenarios of tests/gate/kit/test_lane_report.py (its items), this file their command
(testkit.main): `octo-feather-lane report` (docs/specs/comms.spec.html#factory-report, issue #248)
over a throwaway state dir, offline: the testkit's gh answering only real gh's recorded answers
(testkit/recordings/lane-report.json), the testkit's herdr over the fixture agents (its agents
world), the fixture state (tests/fixtures/lane-report/state) in a temp XDG_STATE_HOME, the fixture
Pi sessions in a temp PI_CODING_AGENT_DIR (RECENT a day ago, OLD nine days ago). Proves
comms#acceptance-report-lanes, #acceptance-report-any-target, #acceptance-report-unreadable,
#acceptance-report-owner-caught, #acceptance-report-lane-numbers
(lane-a: started line's age is its wall time, 2 review rounds, $1.7500 and 2 calls of unknown
cost), #acceptance-report-gate-time (lane-a: its PR's last gate run beside its repo's main's last,
a failed full run and a subset run on an earlier PR commit kept out; lane-b: a subset run on its PR
head never stands in for a gate run, and its repo's main line with no tier, written before runners
recorded one, counts), #acceptance-report-reflection, #acceptance-report-owner-caught-headline,
#acceptance-report-gate-budget, #acceptance-report-skill-reach, #acceptance-report-review-notes
(review_notes, below; #1591), as the expected reports
(tests/fixtures/lane-report/expected*.txt) and each scenario below state them;
#acceptance-report-memory over a stood-in kernel (memory; the expected reports leave the memory
admission block out: it is the box's own memory); #acceptance-report-scratch with the factory dir
in memory, a dir under /dev/shm (scratch_in_memory; on a disk, scratch_on_disk);
#acceptance-report-owner-queue over an ask in the owner's inbox raised by `merge-ask`
(owner_queue, issue 1789); roles#acceptance-overlay-report (overlay_report: the box's role
overlays in a temp XDG_CONFIG_HOME); #acceptance-report-usage and
#acceptance-report-usage-unread (usage: the route testkit/provider.py replaying lane_start.py's
recording, then a closed port). Every scenario runs the brake on its own ground (brake_env: no
route but one it stands in, never the box's route, kit settings or readings). The report never
changes the state dir or the session files but for the brake's stored reading, and exits 0
whatever it cannot read.

Deviations from tests/lane-report.sh (director rulings 2026-11-17), each because real gh answers
replace the old invented o/a and o/b:
- Two real repos, octo-feather for o/a and spec-chat for o/b: lanes a, b and c on
  0xTomDaniel/octo-feather, lane-d (no PR) on 0xTomDaniel/spec-chat, which has no PR at all.
  Lane records and check-runs.jsonl heads bent to real shas: PR 943's commit 6f48fa199bd1 (its
  head when first recorded) for aaaa5..., its commit d1473c1968cc for a5c1..., main
  078a378e0ae6 for 1111a..., main ce16bca17092 for 0000a..., PR 946's head 30466b874223 for
  bbbb5..., spec-chat's one commit 09d5286f16b9 for 1111b.... Every head, repo name and PR
  number in the report changes so.
- PR states and checks are real, as captured (re-captured 2026-12-01, #1388; the main heads
  re-bent to that capture's default-branch commits): lane-a's PR 943 is MERGED, ready, 2 skipped,
  2 success; lane-b's 946 (a closed scratch PR) is CLOSED, ready, 1 failure, 2 success, the
  failure a StatusContext (was OPEN draft, 1 failure, 1 success, the success the StatusContext):
  its commit status gh930-recording, state failure, written once on its head for the first
  recording (director ruling B, 2026-11-17), as neither repo has another; lane-c's PR, #1391
  (captured while its CI ran; was #942, merged since), is ready with 1 in_progress, 2 skipped, 1
  success, and carries the in-progress check wait (`waits: check check in_progress`, lane-a's
  `waits: check e2e in_progress` before).
- Lane-b moved from o/b to o/a (spec-chat has no PR): its main gate time is octo-feather's
  260.75s line; the main line with no tier that counts is lane-d's, on spec-chat (was both b's
  and d's on o/b).
- Gate budget: octo-feather's real gate-budget.toml (300s, share 25%, trend 5) replaces the
  per-case invented files. The fixture's runs read within budget and share (19.75s to spare,
  +12.1% over 250s, 3 runs before) in expected.txt; over budget and GROWN, with the trend limited
  to 5 of 6 earlier runs, comes from local runs the gate_budget scenario adds (380.25s, over by
  80.25s, +52.1% over 250s), not from a 240s file. No budget file is spec-chat's real 404 (not
  o/a's file removed), with local passed full runs on spec-chat's commit. The invalid file is the
  lane's one constructed answer, CONSTRUCTED below (its source says so; the tape holds only real
  answers): the real octo-feather contents response's envelope, its bytes replaced by
  `budget_seconds = "fast"`. The same real answer with keys the report does not read appended
  (OTHERS: the lane start's usage_brake_off_until and a key no reader has yet, #1456) reads as
  without them: those keys are their readers' (octo-feather-lane --help, report).
- GitHub down is testkit gh.py's `down` file (its text the old fake's)."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from lane_start import CLEAR, KEY, RECORDED, closed, replaying
from run_scope import memory_line
from scratch_need import agent_line
from testkit import FIXTURES, ROOT, Scratch, clock, kit, main, tool_homes
from testkit.inbox_merge import AT, EARLIER, raised
from testkit.inbox_merge import World as InboxWorld
from testkit.lane_scratch import agent_root

FX = FIXTURES / "lane-report"
# Real gh's answers to the calls `octo-feather-lane report` makes over these lanes (each
# recording's source): captured by testkit/capture.py from testkit/scenarios/lane-report.json.
TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-report.json"
# Its prior reads (issue 1491: each repository's docs/specs listing and status files), recorded
# apart (testkit/scenarios/lane-report-prior-1491.json), each recording's source naming its capture.
PRIOR_TAPE = TAPE.with_name("lane-report-prior-1491.json")
KIT, SPEC = "0xTomDaniel/octo-feather", "0xTomDaniel/spec-chat"
BUDGET = f"api repos/{KIT}/contents/gate-budget.toml -H Accept: application/vnd.github.raw"
# The one constructed answer (the docstring): the real contents response's envelope (gh 2.102.0,
# 0xTomDaniel/octo-feather, `gh api repos/0xTomDaniel/octo-feather/contents/gate-budget.toml -H
# Accept: application/vnd.github.raw`, 2026-11-17), its bytes an invalid budget.
CONSTRUCTED: dict[str, object] = {
    "request": BUDGET,
    "out": 'budget_seconds = "fast"\n',
    "err": "",
    "exit": 0,
    "source": {"constructed": "no public repo holds an invalid gate-budget.toml"},
}
# gate_budget's blocks, the report's own lines (ages normalized)
OVER = f"""\
gate budget {KIT}: the latest passed full gate run against gate-budget.toml on {KIT}'s default branch
  full gate: 380.25s, head 6f48fa199bd1, started 2026-10-20T11:00:00Z (AGE ago): OVER BUDGET by 80.25s (budget 300s)
  growth: +52.1% over the trend's median 250s (the 5 passed full runs before it); set share 25%: GROWN
  trend: 230s ce16bca17092 2026-10-18T09:00:00Z, 240s ce16bca17092 2026-10-19T08:00:00Z, 250s ce16bca17092 2026-10-19T12:00:00Z, 260.75s 078a378e0ae6 2026-10-20T07:00:00Z, 280.25s 6f48fa199bd1 2026-10-20T10:00:00Z, 380.25s 6f48fa199bd1 2026-10-20T11:00:00Z (passed full runs, oldest first)
  slowest: t2 190s, t3 100.25s, t1 90s"""  # noqa: E501
NO_BUDGET = """\
  full gate: 280.25s, head 09d5286f16b9, started 2026-10-20T10:00:00Z (AGE ago): no budget (gate-budget.toml: none)
  growth: +12.1% over the trend's median 250s (the 3 passed full runs before it); no set share (gate-budget.toml: none)"""  # noqa: E501
INVALID = "  full gate: 380.25s, head 6f48fa199bd1, started 2026-10-20T11:00:00Z (AGE ago): no budget (gate-budget.toml: budget_seconds 'fast' is not a number of the right range; growth_share None is not a number of the right range; trend_runs None is not a number of the right range)"  # noqa: E501
AGE = re.compile(r"\(([0-9]+d)?([0-9]+h)?[0-9]+m ago\)")


def stamp(days: float, fmt: str = "%Y-%m-%dT%H:%M:%SZ") -> str:
    return (dt.datetime.now(dt.UTC) - dt.timedelta(days=days)).strftime(fmt)


# Keys the report does not read, each another reader's (octo-feather-lane --help, report): the lane
# start's switch-off (#1456) and one no reader has yet. Added to the real budget answer's bytes.
OTHERS = 'usage_brake_off_until = "2026-12-10T03:00:00Z"\nsome_later_reader_key = 1\n'


def recordings(*, invalid: bool = False, others: str = "") -> list[dict[str, object]]:
    """The real recordings; INVALID: octo-feather's gate-budget.toml answer the constructed one;
    OTHERS: that answer's bytes with OTHERS appended."""
    real: list[dict[str, object]] = json.loads(TAPE.read_text()) + json.loads(
        PRIOR_TAPE.read_text()
    )
    if others:
        real = [r | {"out": f"{r['out']}{others}"} if r["request"] == BUDGET else r for r in real]
    return [CONSTRUCTED if invalid and r["request"] == BUDGET else r for r in real]


def run(head: str, total: float, start: str, steps: dict[str, float]) -> str:
    """A check-runs.jsonl line: a passed full gate run."""
    steps_ = [{"name": k, "seconds": v, "result": "ok"} for k, v in steps.items()]
    d = {"start": start, "repo": "/src/x", "head": head, "total_s": total, "exit": 0}
    return json.dumps(d | {"tier": "full", "steps": steps_}) + "\n"


def brake_env(s: Scratch) -> dict[str, str]:
    """The env that puts the lane start's brake, which the report runs (comms #report-usage), on
    S's own ground: Pi's config (no route unless a scenario writes one: lane_start.py route) and
    the kit install (no kit settings) under S's root, never the box's; the readings are under S's
    XDG_STATE_HOME, as every report scenario sets it, or its scratch HOME."""
    return {
        "PI_CODING_AGENT_DIR": str(s.root / "pi"),
        "OCTO_FEATHER_KIT_INSTALL": str(s.root / "kit-install"),
    }


class Report:
    def __init__(self, s: Scratch) -> None:
        self.s = s
        s.env |= brake_env(s)
        s.env.pop("HERDR_SESSION", None)
        self.state = s.root / "xdg" / "octo-feather"
        self.pi = s.root / "pi"
        shutil.copytree(FX / "state", self.state)
        shutil.copytree(FX / "sessions", self.pi / "sessions")
        day, old = stamp(1, "%Y-%m-%dT%H:%M:%S.000Z"), stamp(9, "%Y-%m-%dT%H:%M:%S.000Z")
        for p in self.pi.rglob("*.jsonl"):
            p.write_text(p.read_text().replace('"RECENT"', f'"{day}"').replace('"OLD"', f'"{old}"'))
        self.herdr = s.root / "herdr"
        self.herdr.mkdir()
        agents = json.loads((FX / "agents.json").read_text())
        (self.herdr / "agents.json").write_text(json.dumps({a["pane_id"]: a for a in agents}))
        s.env |= {
            "XDG_STATE_HOME": str(s.root / "xdg"),
            "PI_CODING_AGENT_DIR": str(self.pi),
            "FAKE_HERDR": str(self.herdr),
        }
        self.before = self.snap()

    def snap(self) -> list[tuple[str, ...]]:
        """Every entry of the state dir and the Pi dir: path, mode, size, mtime, bytes."""
        out: list[tuple[str, ...]] = []
        for d in (self.state, self.pi):
            for p in sorted(d.rglob("*")):
                st = p.lstat()
                body = ""
                if p.is_file() and st.st_mode & 0o400:
                    body = hashlib.sha256(p.read_bytes()).hexdigest()
                out.append((str(p), str(st.st_mode), str(st.st_size), str(st.st_mtime_ns), body))
        return out

    def report(self, tape: list[dict[str, object]] | None = None, **env: str) -> str:
        """The report (exit 0) over TAPE (every real recording), each request answered afresh;
        the state dir and the session files unchanged by it."""
        self.s.gh.store("tape.json", recordings() if tape is None else tape)
        self.s.gh.store("log", "")
        out = self.s.run([kit("octo-feather-lane"), "report"], env=env).out
        assert self.snap() == self.before, "the report changed the state dir or a session file"
        return out

    def normal(self, out: str) -> str:
        """OUT with now, the state dir, ages and the headline's counts (they move with the date)
        normalized, and the memory admission block, the box's own memory (memory proves it), left
        out."""
        ls = out.split("\n")
        if MEMORY_HEAD in ls:
            i = ls.index(MEMORY_HEAD)
            j = next(k for k in range(i + 1, len(ls)) if not ls[k].startswith("  "))
            del ls[i:j]
        ls[0] = re.sub(r"^report at [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}Z", "report at NOW", ls[0])
        ls[1] = re.sub(
            r": [0-9]+ in the last 7 days, [0-9]+ in the 7 days before$", ": COUNTS", ls[1]
        )
        ls = [x.replace(str(self.state), "STATE").replace(str(self.pi), "PI") for x in ls]
        return "\n".join(AGE.sub("(AGE ago)", x) for x in ls) + "\n"

    def remade(self) -> None:
        self.before = self.snap()


MEMORY_HEAD = "memory admission (octo-feather-scratch memory):"
MIB = 1 << 20
HUGE = 1 << 50  # bytes: a memory peak no box holds
# The kernel stood in (as scratch_admission.py reckoned does): MemAvailable over /proc/meminfo and
# a cgroup tree over /sys/fs/cgroup, in a user, mount and cgroup namespace of the command's own.
BIND = (
    'mount --bind "$1/meminfo" /proc/meminfo && mount --bind "$1/cgroup" /sys/fs/cgroup'
    ' && shift && exec "$@"'
)


def kernel(s: Scratch, *cmd: str) -> list[str]:
    """CMD run over the scenario's stood-in kernel (S's root/kernel), inside no run: its own cgroup
    namespace shows it at the root."""
    unshare = shutil.which("unshare", path="/usr/bin:/bin") or "unshare"
    return [unshare, "-UrmC", "sh", "-c", BIND, "sh", str(s.root / "kernel"), *cmd]


def stat_of(d: Path) -> list[tuple[str, int, int, int]]:
    """Every entry under D: path, mode, size, mtime (a report writes nothing)."""
    out: list[tuple[str, int, int, int]] = []
    for p in sorted(d.rglob("*")):
        st = p.lstat()
        out.append((str(p), st.st_mode, st.st_size, st.st_mtime_ns))
    return out


def memory_world(s: Scratch) -> Path:
    """S's own state dir (its path), no lane record, so no GitHub call; the testkit's Herdr with no
    agent; no Pi session; its own factory dir; inside no run; the brake's ground S's (brake_env)."""
    s.env |= brake_env(s)
    state = s.root / "xdg" / "octo-feather"
    (state / "lanes").mkdir(parents=True)
    herdr = s.root / "herdr"
    herdr.mkdir()
    (herdr / "agents.json").write_text("{}")
    s.env.pop("HERDR_SESSION", None)
    s.env.pop("OCTO_FEATHER_SCRATCH_ROOT", None)
    s.env |= {
        "XDG_STATE_HOME": str(s.root / "xdg"),
        "PI_CODING_AGENT_DIR": str(s.root / "pi"),
        "FAKE_HERDR": str(herdr),
        "OCTO_FEATHER_SCRATCH": str(s.root / "factory"),
    }
    return state


def memory(s: Scratch) -> None:
    """comms#acceptance-report-memory: over a stood-in kernel (MemAvailable 1200 MiB; one lane's
    full gate just started, its run scope octo-feather-run-gate-0123abcd.scope at 100 MiB, a gate
    run's recorded memory peak 400 MiB: need 500.0 MB; another cgroup at 1 GiB), another lane's
    spawn of an implementer, whose recorded peak no box holds, started through the kit's own
    octo-feather-scratch over the same kernel and waiting for memory in the scenario's own state
    dir (no director pane there: nobody told) and factory dir: the report shows the available
    memory, 1.2 GB - 400.0 MB reserved for the starting gate = 800.0 MB, and the waiting spawn
    with its need, 1310720.0 GB, and how long it has waited (memory_world)."""
    state = memory_world(s)
    scratch = kit("octo-feather-scratch")
    memory_line(s, "gate", 400 * MIB, state)
    agent_line(s, scratch, "implementer", "w1:p8", HUGE)
    k = s.root / "kernel"
    k.mkdir()
    (k / "meminfo").write_text(f"MemAvailable:   {1200 * 1024} kB\n")
    gate = k / "cgroup" / "user.slice" / "octo-feather-run-gate-0123abcd.scope"
    other = k / "cgroup" / "user.slice" / "session-1.scope"
    for d, current in ((gate, 100 * MIB), (other, 1024 * MIB)):
        d.mkdir(parents=True)
        (d / "memory.current").write_text(f"{current}\n")
    log = state / "scratch-memory.log"
    spawn = kernel(s, scratch, "agent", "s-5", "--pane", "w2:p5", "--role", "implementer")
    waiting = subprocess.Popen(spawn, env=s.env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(600):
            if log.exists() and " waits for memory, " in log.read_text():
                break
            assert waiting.poll() is None, f"the spawn ended, not waiting: {waiting.communicate()}"
            time.sleep(0.05)
        time.sleep(1)  # a wait of at least a second
        before = stat_of(state)
        out = s.run(kernel(s, kit("octo-feather-lane"), "report")).out
        assert stat_of(state) == before, "the report changed the state dir"
    finally:
        waiting.kill()
        waiting.communicate()
    ls = out.split("\n")
    i = ls.index(MEMORY_HEAD)
    assert ls[i + 1 : i + 4] == [
        (
            "  available: 800.0 MB = MemAvailable (/proc/meminfo) 1.2 GB - 400.0 MB reserved by 1"
            " kit scope starting or running (each max(0, its need - its memory.current)):"
        ),
        (
            "     400.0 MB  run gate: need 500.0 MB, memory.current 100.0 MB; run: reserves for its"
            " life; octo-feather-run-gate-0123abcd.scope"
        ),
        f"  waiting for memory ({log}: each wait begun, not ended, its process alive):",
    ], "\n".join(ls[i:])
    assert re.fullmatch(
        rf"    a spawn of role implementer \(session s-5, pane w2:p5, pid {waiting.pid}\): need"
        r" 1310720\.0 GB, waiting since \S+Z \([1-9][0-9]?s\)",
        ls[i + 4],
    ), "\n".join(ls[i:])
    assert not ls[i + 5].startswith("  "), "\n".join(ls[i:])
    assert ls[-1] == "unread: usage", out  # no route in its brake_env ground


def memory_unread(s: Scratch) -> None:
    """comms #report-facts for the memory admission state: the admission's log of waits
    unreadable, the report names it with the reason, `memory admission` under unread:, and every
    other part still prints (memory_world; the available memory the box's own, read only)."""
    state = memory_world(s)
    log = state / "scratch-memory.log"
    log.write_text("")
    log.chmod(0)
    before = stat_of(state)
    ls = s.run([kit("octo-feather-lane"), "report"]).out.split("\n")
    assert stat_of(state) == before, "the report changed the state dir"
    i = ls.index(MEMORY_HEAD)
    assert re.fullmatch(r"  available: .+", ls[i + 1]), ls[i:]
    unread = rf"  waiting for memory: unread: {re.escape(str(log))}: .*Permission denied.*"
    assert any(re.fullmatch(unread, x) for x in ls[i:]), ls[i:]
    assert ls[-1] == "unread: usage, memory admission", ls[-3:]
    assert any(x.startswith("skill reach") for x in ls), "the rest of the report not printed"


SHM = Path("/dev/shm")  # noqa: S108  a real tmpfs: the box's memory, emptied by each scenario


def two_lanes(s: Scratch, state: Path, f: Path) -> None:
    """In factory dir F, lane gh1's parked worker a1 (2 MiB) and lane gh2's parked b1 (1 MiB),
    each named on its lane's hand-off log in session STATE."""
    s.env["OCTO_FEATHER_SCRATCH"] = str(f)
    agent_root(s, state / "lanes" / "gh1.handoffs.jsonl", "a1", "w1:p2", 2)
    agent_root(s, state / "lanes" / "gh2.handoffs.jsonl", "b1", "w2:p2", 1)


def held(f: Path) -> list[str]:
    """The memory state's scratch lines for factory dir F holding two_lanes's roots (on tmpfs)."""
    return [
        (
            "scratch held in memory: 3.0 MB in 2 roots, 3.0 MB of it parked agents' (factory dir"
            f" {f} on tmpfs; named, not reserved: MemAvailable already leaves it out), by lane,"
            " largest first:"
        ),
        "     2.0 MB  session default lane gh1: 1 root, 2.0 MB parked",
        "     1.0 MB  session default lane gh2: 1 root, 1.0 MB parked",
    ]


def scratch_in_memory(s: Scratch) -> None:
    """comms#acceptance-report-scratch: the factory dir a dir under /dev/shm (a tmpfs, so its
    scratch is memory), two lanes' parked workers holding scratch there (two_lanes): the report's
    memory admission block shows the scratch held in memory, its total and what each lane holds,
    after the available memory's reckoning (memory_world; the box's own kernel)."""
    state = memory_world(s)
    f = Path(tempfile.mkdtemp(prefix="of-report-", dir=SHM))
    try:
        two_lanes(s, state, f)
        out = s.run([kit("octo-feather-lane"), "report"]).out
    finally:
        shutil.rmtree(f)
    sys.stdout.write(out + "\n")
    ls = out.split("\n")
    i = ls.index(MEMORY_HEAD)
    j = next(k for k in range(i, len(ls)) if ls[k].startswith("  waiting for memory"))
    assert ls[j - 3 : j] == [f"  {x}" for x in held(f)], "\n".join(ls[i:])


def scratch_on_disk(s: Scratch) -> None:
    """comms#report-memory: over a stood-in kernel (MemAvailable 1200 MiB), `octo-feather-scratch
    memory` with two_lanes's roots in a dir under /dev/shm names them held in memory; the same roots
    in a factory dir on a disk (the scenario's own, which must be one): no such line; the available
    memory reckoned the same in both."""
    state = memory_world(s)
    (s.root / "kernel" / "cgroup").mkdir(parents=True)
    (s.root / "kernel" / "meminfo").write_text(f"MemAvailable:   {1200 * 1024} kB\n")
    disk = s.root / "factory"
    fs = s.run(["stat", "-f", "-c", "%T", str(s.root)]).out
    assert fs not in ("tmpfs", "ramfs"), f"the scenario's dir is on {fs}, not a disk"
    f = Path(tempfile.mkdtemp(prefix="of-memory-", dir=SHM))
    try:
        two_lanes(s, state, f)
        ram = s.run(kernel(s, kit("octo-feather-scratch"), "memory")).out.split("\n")
    finally:
        shutil.rmtree(f)
    two_lanes(s, state, disk)
    on_disk = s.run(kernel(s, kit("octo-feather-scratch"), "memory")).out.split("\n")
    sys.stdout.write("\n".join(["$ octo-feather-scratch memory  # in memory", *ram]) + "\n")
    sys.stdout.write("\n".join(["$ octo-feather-scratch memory  # on disk", *on_disk]) + "\n")
    available = "available: 1.2 GB = MemAvailable (/proc/meminfo) 1.2 GB - 0 B reserved by 0 kit"
    assert ram[0] == on_disk[0], (ram, on_disk)
    assert ram[0].startswith(available), ram
    assert ram[1:4] == held(f), ram
    assert not any(x.startswith("scratch held") for x in on_disk), on_disk


def expected(s: Scratch) -> None:
    """The fixture state's report is expected.txt; with GitHub unreachable expected-unread.txt;
    a request with no recording is GitHub unread for its lane; with Herdr failing, each lane's
    running line says so, unread names Herdr, the waits stay; the director log's latest
    reflection line two days old: the report shows when it ran, once."""
    r = Report(s)
    got = r.normal(r.report())
    assert got == (FX / "expected.txt").read_text(), f"report differs from expected.txt:\n{got}"
    (s.gh.dir / "down").touch()
    got = r.normal(r.report())
    assert got == (FX / "expected-unread.txt").read_text(), (
        f"report differs from expected-unread.txt:\n{got}"
    )
    (s.gh.dir / "down").unlink()
    out = r.report([t for t in recordings() if not str(t["request"]).startswith("pr view 943 ")])
    unrecorded = (
        "  pr: #943 unread: GitHub: gh pr view 943 failed (fake gh: no recording for call 1"
    )
    assert any(x.startswith(unrecorded) for x in out.split("\n")), f"unrecorded: {out}"
    assert "unread: usage, GitHub (lane-a)" in out.split("\n")[-1], f"unrecorded: {out}"
    (r.herdr / "down").touch()
    out_ls = r.report().split("\n")
    running = (
        "  running: unread: Herdr: herdr agent list failed (error: could not connect to herdr "
        "server)"
    )
    assert out_ls.count(running) == 4, f"Herdr failing: {out_ls}"
    assert "unread: usage, Herdr" in out_ls, f"Herdr failing: {out_ls}"
    waits = re.compile(r"  waits: owner gate merge asked 2026-10-22T14:00:00Z \(.*\)")
    assert any(waits.fullmatch(x) for x in out_ls), f"Herdr failing: {out_ls}"
    (r.herdr / "down").unlink()
    two = stamp(2)
    with (r.state / "director.handoffs.jsonl").open("a") as f:
        f.write(
            '{"at": "2026-10-01T09:00:00Z", "kind": "reflection", "findings": 0, '
            '"questions": ["owner-asked"]}\n'
            f'{{"at": "{two}", "kind": "reflection", "findings": 1, '
            '"questions": ["owner-asked"]}\n'
        )
    r.remade()
    lines = [x for x in r.report().split("\n") if x.startswith("director reflection")]
    assert len(lines) == 1, f"director reflection two days ago: {lines}"
    assert re.fullmatch(rf"director reflection: last ran {two} \(2d0h[0-9]m ago\)", lines[0]), lines


LATER = "2026-12-11T03:15:52Z"  # an hour after the merge ask (testkit/inbox_merge.py's AT)


def queue(out: str) -> list[str]:
    """The owner queue's lines of report OUT."""
    ls = out.split("\n")
    i = next((k for k, x in enumerate(ls) if x.startswith("owner queue:")), len(ls))
    j = next((k for k in range(i + 1, len(ls)) if not ls[k].startswith("  lane ")), len(ls))
    return ls[i:j]


def owner_queue(s: Scratch) -> None:
    """comms#acceptance-report-owner-queue: lane gh98's tier 3 merge ask raised by `merge-ask`
    (testkit/inbox_merge.py's World: an ask in the owner's inbox, gh98-1, now) and lane gh99's spec
    review awaiting Accept since four hours before (its hand-written gate line, asked): the
    report's owner queue lists both, oldest first, each with its lane, gate and age, and each
    lane's waits line names its gate. The owner then answers gh98-1 merge: the next report's
    queue holds lane gh99's alone, the answered ask no longer pending."""
    w = InboxWorld(s)
    w.tape("listed", "answered")  # show reads the PR's head first, as list does
    lanes = Path(s.env["XDG_STATE_HOME"]) / "octo-feather" / "lanes"
    (lanes / "gh99.toml").write_text(
        'supervisor = "zs2:p1"\nrepository = "0xTomDaniel/octo-feather-realcase"\n'
        'issue = "gh99"\ngoal = "spec review"\nstarted_at = "2026-12-10T00:00:00Z"\n'
    )
    (lanes / "gh99.handoffs.jsonl").write_text(
        json.dumps({"at": EARLIER, "kind": "gate", "gate": "spec-review", "event": "asked"}) + "\n"
    )
    raised(w, "gh98-1")
    at = next(x for x in w.inbox("show", "gh98-1").out.splitlines() if x.startswith("raised: "))
    at = at.split(" ")[1]  # when merge-ask raised it, as the inbox holds it
    clock(s, LATER)
    out = s.run([kit("octo-feather-lane"), "report"], env=brake_env(s)).out
    review = rf"  lane gh99 gate spec-review asked {EARLIER} \(5h0m ago\)"
    merge = rf"  lane gh98 gate merge asked {at} \((59|1h0)m ago\)"
    got = queue(out)
    assert got[0] == "owner queue:", out
    assert len(got) == 3, got
    assert re.fullmatch(review, got[1]), got
    assert re.fullmatch(merge, got[2]), got
    waits = merge.replace("  lane gh98 gate", "  waits: owner gate")
    assert any(re.fullmatch(waits, x) for x in out.split("\n")), out
    clock(s, AT)  # the recorded answer's comment names its time
    assert w.inbox("answer", "gh98-1", "merge").out.startswith("inbox: answer to gh98-1 recorded")
    clock(s, LATER)
    got = queue(s.run([kit("octo-feather-lane"), "report"], env=brake_env(s)).out)
    assert len(got) == 2, got
    assert re.fullmatch(review, got[1]), got


def gate_budget(s: Scratch) -> None:
    """Gate budget against octo-feather's real file (300s, share 25%, trend 5): over the budget
    and GROWN, the trend the 5 passed full runs before the latest of 6 (the oldest left out), the
    slowest steps; no budget file (spec-chat's real 404); an invalid one (named under unread:).
    A report fact: the exit stays 0. (Within budget and share: expected.txt.)"""
    r = Report(s)
    main_old, pr_head = (
        "ce16bca17092743cdf888b45479c139277d9d5c4",
        "6f48fa199bd18b911216980958cd23504419913a",
    )
    with (r.state / "check-runs.jsonl").open("a") as f:
        f.write(
            run(main_old, 220.0, "2026-10-18T08:00:00Z", {"t1": 220.0})
            + run(main_old, 230.0, "2026-10-18T09:00:00Z", {"t1": 230.0})
            + run(pr_head, 380.25, "2026-10-20T11:00:00Z", {"t1": 90.0, "t2": 190.0, "t3": 100.25})
        )
    r.remade()

    def block(out: str, repo: str) -> list[str]:
        ls = out.split("\n")
        i = ls.index(next(x for x in ls if x.startswith(f"gate budget {repo}:")))
        j = next(k for k in range(i + 1, len(ls)) if not ls[k].startswith("  "))
        return [AGE.sub("(AGE ago)", x) for x in ls[i:j]]

    got = "\n".join(block(r.report(), KIT))
    assert got == OVER, f"over budget and grown: want\n{OVER}\ngot\n{got}"
    out = r.report(recordings(others=OTHERS))  # other readers' keys: the budget read all the same
    got = "\n".join(block(out, KIT))
    assert got == OVER, f"with other readers' keys: want\n{OVER}\ngot\n{got}"
    assert f"unread: gate-budget.toml ({KIT})" not in out, out
    spec_main = "09d5286f16b93ff48c455cac1925085b2f236d48"
    with (r.state / "check-runs.jsonl").open("a") as f:
        for at, t in (
            ("2026-10-19T08:00:00Z", 240.0),
            ("2026-10-19T12:00:00Z", 250.0),
            ("2026-10-20T07:00:00Z", 260.75),
            ("2026-10-20T10:00:00Z", 280.25),
        ):
            f.write(run(spec_main, t, at, {"t1": t}))
    r.remade()
    out = r.report()
    got = "\n".join(block(out, SPEC)[1:3])
    assert got == NO_BUDGET, f"no budget file: want\n{NO_BUDGET}\ngot\n{got}"
    assert out.split("\n")[-1] == "unread: usage", f"no budget file: {out}"
    out = r.report(recordings(invalid=True))
    got = block(out, KIT)[1]
    assert got == INVALID, f"invalid budget file: want\n{INVALID}\ngot\n{got}"
    assert out.split("\n")[-1] == f"unread: usage, gate-budget.toml ({KIT})", (
        f"invalid budget file: {out}"
    )


def headline(s: Scratch) -> None:
    """The headline (comms #report-owner-caught): a director log of owner-caught findings 2, 3
    (fractional seconds, an offset) and 9 days ago, one with no readable at: the report's line
    after its first, before any lane, counts each week; the per-class block. No spend ledger and no
    gate run trend: said per lane, nothing else changes."""
    r = Report(s)
    two, nine = stamp(2), stamp(9)
    three = stamp(3, "%Y-%m-%dT%H:%M:%S.123456+00:00")
    (r.state / "director.handoffs.jsonl").write_text(
        "".join(
            f'{{"at": "{at}", "kind": "finding", "class": "owner-caught-{c}", "summary": "{x}"}}\n'
            for at, c, x in (
                (two, "x", "a"),
                (two, "y", "b"),
                (nine, "x", "c"),
                ("soon", "x", "d"),
                (three, "z", "e"),
            )
        )
    )
    r.remade()
    out = r.report().split("\n")
    assert out[1] == (
        "owner-caught (headline, director.handoffs.jsonl): 3 in the last 7 days, 1 in the 7 days "
        "before; 1 with no readable at, not counted"
    ), f"headline: want it second, before any lane: {out[:3]}"
    assert any(re.fullmatch(r"  class owner-caught-x: count 3, last seen .*", x) for x in out), out
    z = re.compile(
        rf"  class owner-caught-z: count 1, last seen {re.escape(three.split('.')[0])}Z \(.* ago\)"
    )
    assert any(z.fullmatch(x) for x in out), f"headline: the per-class block changed: {out}"
    (r.state / "spend.jsonl").unlink()
    (r.state / "check-runs.jsonl").unlink()
    r.remade()
    out = r.report().split("\n")
    assert out.count("  spend: no spend recorded (spend.jsonl: none)") == 4, f"no ledger: {out}"
    assert out.count("  gate time: no gate run recorded (check-runs.jsonl: none)") == 4, (
        f"no ledger: {out}"
    )
    assert f"gate budget {KIT}: no gate run recorded (check-runs.jsonl: none)" in out, (
        f"no ledger: {out}"
    )
    assert "unread: usage" in out, f"no ledger: {out}"


def skill_reach(s: Scratch) -> None:
    """With no spend ledger and no gate run trend (no notes): no read alone: the session of the
    sed script, the grep, the aborted batch and the failed reads reads none. An unreadable Pi
    session file: named under unread:, the rest of the skill reach still counted (the code
    reviewer's only session unread)."""
    r = Report(s)
    for f in ("spend.jsonl", "check-runs.jsonl"):  # no ledger notes between skill reach and unread
        (r.state / f).unlink()
    r.remade()
    mention = s.root / "pi-mention" / "sessions" / "--w-b--"
    mention.mkdir(parents=True)
    shutil.copy(r.pi / "sessions" / "--w-b--" / "impl-3.jsonl", mention)
    out = r.report(PI_CODING_AGENT_DIR=str(s.root / "pi-mention"))
    reach = out[out.index("skill reach") :]
    assert reach == (
        "skill reach (Pi sessions active in the last 7 days; per role: skill read/offered, "
        "sessions):\n"
        "  implementer (1 session): commit 0/1, tdd 0/1\nunread: usage"
    ), f"mentions counted as reads: {reach}"
    (r.pi / "sessions" / "--w-b--" / "review-1.jsonl").chmod(0)
    r.remade()
    ls = r.report().split("\n")
    unread = re.compile(r"  unread: Pi session --w-b--/review-1\.jsonl: .*Permission denied.*")
    assert any(unread.fullmatch(x) for x in ls), f"unreadable session: {ls}"
    assert "  implementer (4 sessions): commit 1/4, tdd 3/4" in ls, f"unreadable session: {ls}"
    assert not any(x.startswith("  code reviewer") for x in ls), f"unreadable session: {ls}"
    assert "unread: usage, Pi session --w-b--/review-1.jsonl" in ls, f"unreadable session: {ls}"


# review_notes's lines (comms #report-review-notes): lane-a and lane-c's logs, two classes each.
URL_A = "https://github.com/0xTomDaniel/octo-feather/issues/1462"
URL_C = "https://github.com/0xTomDaniel/octo-feather/issues/1463"
CLEARED = "0123456789abcdef0123456789abcdef01234567"
NOTES_A = [
    {"kind": "finding", "source": "code-review", "class": "stale-doc", "blocking": False},
    {"kind": "finding", "source": "code-review", "class": "stale-doc", "blocking": False},
    {"kind": "finding", "source": "code-review", "class": "stale-doc", "blocking": True},
    {
        "kind": "shadow",
        "pr": 943,
        "head": "6f48fa1",
        "class": "partial-promotion",
        "where": "app.py",
    },
    {"kind": "escape", "class": "partial-promotion", "where": "app.py", "evidence": URL_A},
]
NOTES_C = [
    {"kind": "finding", "source": "code-review", "class": "partial-promotion", "blocking": False},
    {"kind": "finding", "source": "qc", "class": "lost-edit", "blocking": False},
    {"kind": "shadow", "pr": 946, "head": "30466b8", "class": "lost-edit", "where": "app.py:4"},
    {"kind": "escape", "class": "lost-edit", "where": "app.py", "evidence": URL_C},
    {
        "kind": "escape",
        "class": "lost-edit",
        "where": "app.py",
        "evidence": URL_C,
        "commit": CLEARED,
    },
]
REVIEW_NOTES = f"""\
review notes (per open lane and class: notes, would-be notes, escapes; hand-off logs):
  lane lane-a class partial-promotion: notes 0, would-be notes 1, escapes 1
  lane lane-a class stale-doc: notes 2, would-be notes 0, escapes 0
  lane lane-c class lost-edit: notes 0, would-be notes 1, escapes 1
  lane lane-c class partial-promotion: notes 1, would-be notes 0, escapes 0
escapes (lanes/*.handoffs.jsonl, lanes/archive/*.handoffs.jsonl):
  open: class partial-promotion at app.py, seen {URL_A} (lane lane-a, 2026-10-23T09:04:00Z (AGE ago))
  cleared: class lost-edit at app.py by {CLEARED[:12]} (lane lane-c, 2026-10-23T09:04:00Z (AGE ago))"""  # noqa: E501


def review_notes(s: Scratch) -> None:
    """comms#acceptance-report-review-notes: two open lanes' logs (lane-a, lane-c) holding code
    review notes, would-be notes (shadow lines) and escapes of two classes each, lane-c's escape
    cleared; a qc note and a blocking finding not counted: the report's block counts each per lane
    and class and lists the open escape with its class and where, then the cleared one. The
    fixture state as Report's, its GitHub the real recordings' tape (no store: check-fake-gh)."""
    s.env |= brake_env(s)
    s.env.pop("HERDR_SESSION", None)
    state = s.root / "xdg" / "octo-feather"
    shutil.copytree(FX / "state", state)
    herdr = s.root / "herdr"
    herdr.mkdir()
    agents = json.loads((FX / "agents.json").read_text())
    (herdr / "agents.json").write_text(json.dumps({a["pane_id"]: a for a in agents}))
    pi = s.root / "pi"
    pi.mkdir()
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "PI_CODING_AGENT_DIR": str(pi)}
    s.env |= {"FAKE_HERDR": str(herdr)}
    for name, lines in (("lane-a", NOTES_A), ("lane-c", NOTES_C)):
        with (state / "lanes" / f"{name}.handoffs.jsonl").open("a") as f:
            for n, d in enumerate(lines):
                f.write(json.dumps({"at": f"2026-10-23T09:0{n}:00Z"} | d) + "\n")
    s.gh.store("tape.json", recordings())
    ls = s.run([kit("octo-feather-lane"), "report"]).out.split("\n")
    i = ls.index(next(x for x in ls if x.startswith("review notes")))
    got = "\n".join(AGE.sub("(AGE ago)", x) for x in ls[i : i + 8])
    assert got == REVIEW_NOTES, f"review notes: want\n{REVIEW_NOTES}\ngot\n{got}"


def usage_of(out: str) -> str:
    """Report OUT's usage line (comms #report-usage), the line after the headline."""
    return out.split("\n")[2]


# The recorded reading (lane_start.py RECORDED) read three hours on, the route down: the same week.
LATER_NOW = "2026-11-28T09:19:36Z"
CLOCK = f"clock overridden: OCTO_FEATHER_NOW={LATER_NOW}; "
DOWN = "GET {host}/v1/models: [Errno 111] Connection refused"
# Not read at LATER_NOW: the bar filled to the last reading's 19%, not carried, against the line at
# LATER_NOW, worked by hand from #lanes-start-pace-formula (head start and reserve a tenth each):
# the week began 2026-11-26T03:00Z, 195576 s of 604800 in, so 32.3% elapsed; the line
# 0.1 + 0.8 x 0.32337 = 35.9%, 16.9 points over the 19%. The bar: 19% fills 9, the time's mark in
# cell 16, the line's in 17.
LAST = (
    "last reading at 2026-11-28T06:19:36Z, its use not carried, against the line now: 7d"
    " [=========.......|^" + "." * 32 + "] (= used, | time, ^ pace line) 19% used, 32.3% of the"
    " week elapsed, pace line 35.9% (head start 10%, reserve 10%, usage_head_start from box file"
    " {box}, usage_reserve from box file {box}), 16.9 points of room under it,"
    " reset 2026-12-03T03:00:00Z"
)
# The box file's pace settings: the spec's defaults, so the start's figures (CLEAR), each from it.
PACE = "usage_head_start = 0.1\nusage_reserve = 0.1\n"
OFF = "; usage brake off until 2026-12-10T03:00:00Z (usage_brake_off_until from box file {box})"


def usage(s: Scratch) -> None:
    """comms#acceptance-report-usage, #acceptance-report-usage-unread: a scratch world
    (memory_world) whose box file sets usage_reserve 0.1, the route testkit/provider.py
    replaying the real recording: the report's usage line, after the headline, is the lane
    start's bar and figures for that reading (lane_start.py CLEAR, worked by hand there), and
    the brake stored it, nothing else written, no setting logged, the key nowhere. The route
    then down, OCTO_FEATHER_NOW three hours on, the same week: the bar filled to that last
    reading, not carried, its time named, the usage not read now and named under unread:; with
    the box's own clock, after that week's reset: no reading this week, no bar. The brake
    switched off: the line says until when. A box file that cannot be used, or whose head start
    and reserve leave no pace line: said in the usage line, the rest of the report printed."""
    state = memory_world(s)
    box = s.home / ".config" / "octo-feather" / "box.toml"
    box.parent.mkdir(parents=True)
    box.write_text(PACE)
    clear = CLEAR.replace("{source}", f"box file {box}")
    readings = state / "usage-readings.jsonl"
    lane = [kit("octo-feather-lane"), "report"]
    before = stat_of(state)
    with replaying(s, RECORDED) as host:
        out = s.run(lane).out
    assert usage_of(out) == clear.format(host=host), out
    assert out.split("\n")[-1] == "unread: none", out
    window = {"used": 0.19, "reset": "2026-12-03T03:00:00Z"}
    stored = [json.loads(x) for x in readings.read_text().splitlines()]
    assert stored == [{"at": "2026-11-28T06:19:36Z", "windows": {"7d": window}}], stored
    after = [x for x in stat_of(state) if x[0] != str(readings)]
    assert after == before, "the report wrote more than the brake's reading, or logged a setting"
    assert KEY not in out + readings.read_text(), out

    host = closed(s)
    down = DOWN.format(host=host)
    out = s.run(lane, env={"OCTO_FEATHER_NOW": LATER_NOW}).out
    assert usage_of(out) == f"{CLOCK}usage: not read now ({down}); {LAST.format(box=box)}", out
    assert out.split("\n")[-1] == "unread: usage", out
    assert [json.loads(x) for x in readings.read_text().splitlines()] == stored, "stored unread"
    got = usage_of(s.run(lane).out)
    assert got == f"usage: not read now ({down}); no reading this week", got

    box.write_text(PACE + 'usage_brake_off_until = "2026-12-10T03:00:00Z"\n')
    with replaying(s, RECORDED) as host:
        got = usage_of(s.run(lane).out)
    assert got == clear.format(host=host) + OFF.format(box=box), got

    box.write_text('lane_limit = "ten"\n')
    with replaying(s, RECORDED) as host:
        out = s.run(lane).out
    bad = f"usage: not read now (refused (settings): {box}: lane_limit 'ten' is no count"
    assert usage_of(out).startswith(bad), out
    assert any(x.startswith("skill reach") for x in out.split("\n")), "the rest not printed"
    assert out.split("\n")[-1] == "unread: usage", out

    box.write_text("usage_head_start = 0.5\nusage_reserve = 0.5\n")  # together 1: no pace line
    with replaying(s, RECORDED) as host:
        out = s.run(lane).out
    none = (
        f"usage: not read now (refused (settings): usage_head_start 0.5 from box file {box} and"
        f" usage_reserve 0.5 from box file {box} leave no pace line, the two together under 1;"
    )
    assert usage_of(out).startswith(none), out
    assert any(x.startswith("skill reach") for x in out.split("\n")), "the rest not printed"
    assert out.split("\n")[-1] == "unread: usage", out


OVERLAY_HEAD = "roles off default (the box's role overlays now, roles #role-overlay):"


def overlay_report(s: Scratch) -> None:
    """roles#acceptance-overlay-report: a box whose role overlay for the code reviewer (the scratch
    XDG_CONFIG_HOME's octo-feather/agents/code-reviewer.md) sets a model other than its role
    file's: the report names the code reviewer off its default with the model, its value and the
    overlay file; with no overlay, no line; with one setting a model of the implementer's family,
    which the launcher refuses, it names it refused at launch, never in effect. The fixture state
    as review_notes', its GitHub the real recordings' tape (no store: check-fake-gh)."""
    s.env |= brake_env(s)
    s.env.pop("HERDR_SESSION", None)
    shutil.copytree(FX / "state", s.root / "xdg" / "octo-feather")
    herdr = s.root / "herdr"
    herdr.mkdir()
    agents = json.loads((FX / "agents.json").read_text())
    (herdr / "agents.json").write_text(json.dumps({a["pane_id"]: a for a in agents}))
    (s.root / "pi").mkdir()
    s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "PI_CODING_AGENT_DIR": str(s.root / "pi")}
    s.env |= {"FAKE_HERDR": str(herdr), "XDG_CONFIG_HOME": str(s.root / "config")}
    s.env |= tool_homes()  # the overlay is read with the kit's uv (scripts/box_config.py)
    s.gh.store("tape.json", recordings())

    def report() -> str:
        return s.run([kit("octo-feather-lane"), "report"]).out

    assert "roles off default" not in report(), "no overlay: no line"
    own = re.findall(
        r"^model: *(\S+)$", (ROOT / "agents" / "code-reviewer.md").read_text(), re.MULTILINE
    )
    model = "openai/gpt-6-luna"
    assert own == ["openai/gpt-6.3-astra"], f"the fixture needs the role file's model: {own}"
    f = s.root / "config" / "octo-feather" / "agents" / "code-reviewer.md"
    f.parent.mkdir(parents=True)
    f.write_text(f"---\n# a lighter reviewer on this box\nmodel: {model}\n---\n")
    ls = report().split("\n")
    i = ls.index(OVERLAY_HEAD)
    want = f"  code-reviewer: model {model} (role file: openai/gpt-6.3-astra), role overlay {f}"
    assert ls[i + 1] == want, ls[i:]
    assert not ls[i + 2].startswith("  "), f"one line, the code reviewer's: {ls[i:]}"
    # a model of the implementer's family: the launcher refuses it, so it is named refused, never
    # in effect
    f.write_text("---\nmodel: anthropic/claude-sonnet-5-5\n---\n")
    ls = report().split("\n")
    i = ls.index(OVERLAY_HEAD)
    refused = (
        f"  refused at launch: code-reviewer: role overlay {f}: the reviewer must use a different "
        "family from the implementer's"
    )
    assert ls[i + 1].startswith(refused), ls[i:]
    assert not ls[i + 2].startswith("  "), f"one line, the refusal: {ls[i:]}"


if __name__ == "__main__":
    main(
        expected,
        owner_queue,
        gate_budget,
        headline,
        skill_reach,
        review_notes,
        memory,
        memory_unread,
        scratch_in_memory,
        scratch_on_disk,
        overlay_report,
        usage,
    )
