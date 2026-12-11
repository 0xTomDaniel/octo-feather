"""The scenarios of tests/gate/kit/test_lane_post_merge_map.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane post-merge step 5, the coverage map (issue 1250; quality
#acceptance-map-after-merge, #acceptance-map-full-daily, #acceptance-map-full-owed,
#acceptance-map-build-failed), offline.

The world: a target repo's origin (main: B, then five merge commits M1 to M5, each changing
files) and its clone, the director's checkout, on main at B, its gate-budget.toml's full build cap
(map_full_wall_seconds) 60 s; a kit install clone of another repo (o/kit: step 3 leaves it
unchanged); the testkit's fake gh holding PRs 7 to 11 (lanes gh7 to gh11) merged as M1 to M5,
with no CI workflow (step 2 ok at once); the testkit's Herdr stand-in
with the director's pane w9:p99 (director.toml) under the kit's own herdr-say; the testkit's
systemd stand-in (testkit/systemd.py) as systemd-run and systemctl, each unit's end in its log;
a scratch state dir (XDG_STATE_HOME), its slots dir holding the box's fast-run turns.
The target's fast-map recipe is a stand-in build (fake_map.py, committed in the target): the job's
real `just fast-map --since-newest` is proven at its own seam (tests/gate/kit/fast_map.py,
incremental); here what the routine runs is what is proven: the stand-in logs each call (HEAD, its
arguments, its nice value, its checkout, its TMPDIR) to MAP_LOG, then, while MAP_LOG.slow exists,
sleeps (a build outrunning any cap or limit), then, unless MAP_LOG.fail exists, writes a
map for HEAD into the clone's map dir. Each unit runs on the testkit's monotonic clock where a
scenario sets one (testkit.Monotonic), so no full build's cap is reached until the test moves
it. The clone's map dir starts with the map at B and the build record naming B's full map built
an hour before (or more than a day: full_daily).

after_merge: both fast-run turns held (two fast runs live, so the next would wait), PR 7's
routine starts the clone's map job and goes on (exit 3, step 8 pending), its map not yet built;
PR 8's is queued behind it, PR 9's replaces PR 8's; the job's lines say it waits for a free
turn, and no build has run. Once a turn is free the job builds M1, then
M3, each `just fast-map --since-newest` at its merge commit in a scratch worktree (removed
after), at nice 19; M2 is never mapped, and every unit ended.
full_daily: the last full map built more than a day before, so PR 7's build is a full `just
fast-map`; it outruns its cap (the units' clock moved past it while it runs, issue 1510): it is
stopped, and the same job re-maps M1 onto the newest map; the record keeps B's full map and holds
the full build owed, and the director gets one message naming why. PR 8's routine tries the full
build again, which outruns its cap again: M2 re-mapped, no second message. Two days later
(testkit clock) PR 9's runs out again: one more message. PR 10's full build ends within its cap:
recorded as the new full map, nothing owed; PR 11's then re-maps only. No build's TMPDIR is left.
build_failed: the build writes no map (the stand-in fails): the maps stay as they were (B's
alone), and the director gets one message naming the failure; a unit killed at its limit while
building (the stand-in build still running, the systemd stand-in's FAKE_SYSTEMD_LIMIT_AT) the
same, through the unit's stop hook. Then, both fast-run turns held, PR 9's job waits for a turn
until its unit is killed at its limit: no build ran, the maps stay as they were, and the
director's one message for it says the job never got a fast-run turn, not that a build failed
(issue 1451); the record's last result is no turn.
Each routine's step 5 line and summary say what the job did (started, queued), never ok.
"""

from __future__ import annotations

import datetime as dt
import fcntl
import json
import os
import re
import sys
import time
from pathlib import Path

import tomllib
from herdr_messaging import ASSETS, agent, herdr_world, lines
from testkit import HERE, ROOT, Monotonic, Ran, Scratch, clock, main, small_kit

H = "1234567890abcdef1234567890abcdef12345678"  # each PR's pinned head
DIRECTOR = "w9:p99"
JUSTFILE = 'set positional-arguments\n\nfast-map *args:\n    @python3 fake_map.py "$@"\n'
FAKE_MAP = """import json, os, subprocess, sys, time
from pathlib import Path

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()

head, log = git("rev-parse", "HEAD"), os.environ["MAP_LOG"]
slow = Path(log + ".slow").exists()  # read before the call is logged: a test then removes it
call = {"head": head, "args": sys.argv[1:], "nice": os.getpriority(os.PRIO_PROCESS, 0)}
call["top"] = git("rev-parse", "--show-toplevel")
call["tmp"] = os.environ.get("TMPDIR")
with open(log, "a") as f:
    f.write(json.dumps(call) + "\\n")
if slow:
    time.sleep(600)
if Path(log + ".fail").exists():
    sys.exit("fake fast-map: failed, no map written")
d = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
d = d / "octo-feather" / "fast-map"
d.mkdir(parents=True, exist_ok=True)
(d / (head + ".json")).write_text(json.dumps({"head": head, "items": {}, "not_passed": []}))
print("fast-map: 0 test items re-mapped at " + head[:12])
"""
NO_LEVER = "; parity pass: skipped: {top} has no parity lever (tests/parity/lever.py) at {m}"
STEP5 = (
    "step 5 coverage map: started: coverage map: started: unit {unit} (systemd-run --user, limit"
    " 3660s, a due full build's wall cap 60s, past it the merge re-mapped onto the newest map and"
    " the full build owed to the next merge, its lines in {maps}/build.log) builds the map for {m};"
    " the routine goes on without it" + NO_LEVER
)
UNIT = "octo-feather-fast-map-"  # the job unit's name, its clone id after it (--help, step 5)
GREEN = (
    "post-merge {lane} PR #{pr}: step 1 merged ok; step 2 main CI ok; step 3 kit refresh ok; "
    "step 4 checkout ok; step 5 coverage map {map}; step 6 stale agents ok; step 7 tell "
    "supervisors ok; step 8 teardown pending"
)


def build(p: Scratch) -> None:
    """origin.git (main: B, M1 to M5), the target clone on main at B, the kit install."""
    o, seed = p.root / "origin.git", p.root / "seed"
    p.run(["git", "init", "-q", "--bare", "-b", "main", str(o)])
    p.git(p.root, "init", "-q", "-b", "main", str(seed))
    (seed / "tests").mkdir()
    for n, files in enumerate(
        [
            {"justfile": JUSTFILE, "fake_map.py": FAKE_MAP, "tests/test_a.py": "", "x.py": ""}
            | {"gate-budget.toml": "map_full_wall_seconds = 60\n"},
            {"tests/test_a.py": "# m1\n", "x.py": "# m1\n"},
            {"tests/test_b.py": "# m2\n"},
            {"x.py": "# m3\n"},
            {"tests/test_b.py": "# m4\n"},
            {"x.py": "# m5\n"},
        ]
    ):
        for f, text in files.items():
            (seed / f).write_text(text)
        p.git(seed, "add", "-A")
        p.git(seed, "commit", "-qm", f"c{n}")
    p.git(seed, "push", "-q", str(o), "HEAD:main")
    p.run(["git", "clone", "-q", str(o), str(p.root / "target")])
    p.run(["git", "clone", "-q", str(o), str(p.root / "kit")])
    p.git(p.root / "kit", "remote", "set-url", "origin", "https://github.com/o/kit.git")


class World:
    """The prepared world in S, the target on main at B, its maps: B's, and the record of B's full
    map built AGE seconds before; `post_merge` runs the routine for PR N."""

    def __init__(self, s: Scratch, age: float = 3600) -> None:
        s.prepare("lane-post-merge-map", build)
        self.s, self.t = s, s.root / "target"
        self.b, *self.m = s.git(self.t, "rev-list", "--reverse", "origin/main").split("\n")
        s.git(self.t, "checkout", "-q", "-B", "main", self.b)
        self.maps = self.t / ".git" / "octo-feather" / "fast-map"
        self.maps.mkdir(parents=True)
        self.map(self.b)
        at = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=age)
        full = {"merge": self.b, "at": at.isoformat(timespec="seconds")}
        record = {"running": None, "queued": None, "last": None, "full": full}
        (self.maps / "build.json").write_text(json.dumps(record))
        self.unit = ""  # the job's unit, as the first started line names it (started)
        s.gh.store("repo.json", {"nameWithOwner": "o/r"})
        s.gh.store("api/repos/o/kit.json", {"nameWithOwner": "o/kit"})
        for n, m in zip((7, 8, 9, 10, 11), self.m, strict=True):
            pr = {"state": "MERGED", "headRefOid": H, "mergeCommit": {"oid": m}}
            pr |= {"baseRefName": "main", "headRefName": f"gh{n}", "title": f"t{n}"}
            s.gh.put(n, pr | {"url": f"https://github.com/o/r/pull/{n}"})
            tree = [{"path": "README.md", "type": "blob", "sha": "r"}]  # no CI workflow
            s.gh.store(f"api/repos/o/r/git/trees/{m}.json", {"sha": m, "tree": tree})
        self.herdr = herdr_world(s, {DIRECTOR: agent(DIRECTOR, "director", "idle")})
        self.state = s.root / "state"
        # its runs reckoned by a kit of its own (testkit small_kit; #1671)
        self.lane_cmd = str(small_kit(s) / "scripts" / "octo-feather-lane")
        (self.state / "octo-feather" / "slots").mkdir(parents=True)
        (self.state / "octo-feather" / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        (s.bin / "systemd-run").symlink_to(HERE / "systemd.py")
        self.syslog, self.log = s.root / "systemd.log", s.root / "map.log"
        for k in ("VIRTUAL_ENV", "GH_REPO"):
            s.env.pop(k, None)
        s.env |= {
            "XDG_STATE_HOME": str(self.state),
            "OCTO_FEATHER_KIT_INSTALL": str(s.root / "kit"),
            "FAKE_SYSTEMD_LOG": str(self.syslog),
            "MAP_LOG": str(self.log),
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
        }

    def map(self, head: str) -> None:
        (self.maps / f"{head}.json").write_text(
            json.dumps({"head": head, "items": {"tests/test_a.py::t": ["x.py"]}, "not_passed": []})
        )

    def post_merge(self, n: int, want: int = 3, word: str = "started", **env: str) -> Ran:
        r = self.s.run(
            [self.lane_cmd, "post-merge", str(n), H, "--lane", f"gh{n}"],
            want=want,
            cwd=self.t,
            env=env,
        )
        sys.stdout.write(f"$ octo-feather-lane post-merge {n} ...  # exit {r.rc}\n{r.out}\n")
        assert r.out.split("\n")[-1] == GREEN.format(lane=f"gh{n}", pr=n, map=word), r.out
        return r

    def step5(self, r: Ran) -> str:
        return next(x for x in r.out.split("\n") if x.startswith("step 5 "))

    def ended(self, units: int) -> None:
        """Waits until UNITS map job units have ended (each logged after its stop hook ran)."""
        end = time.monotonic() + 60
        while sum(f"unit {self.unit} ended" in x for x in lines(self.syslog)) < units:
            assert time.monotonic() < end, f"units never ended: {lines(self.syslog)}"
            time.sleep(0.1)
        build_log = self.maps / "build.log"
        sys.stdout.write(
            f"# the job's lines\n{build_log.read_text() if build_log.exists() else ''}"
        )

    def waiting(self) -> None:
        """Waits until the job's lines (build.log) say it waits for a free fast-run turn; the
        bound is for safety only."""
        log, said = self.maps / "build.log", "map job: waiting for a free fast-run turn (held: "
        end = time.monotonic() + 60
        while said not in (log.read_text() if log.exists() else ""):
            assert time.monotonic() < end, f"the job never said it waits: {lines(log)}"
            time.sleep(0.1)

    def building(self, m: str) -> None:
        """Waits until the stand-in build of M has started; the bound is for safety only."""
        end = time.monotonic() + 60
        while m not in [c["head"] for c in self.calls()]:
            assert time.monotonic() < end, f"no build of {m[:12]} began: {self.calls()}"
            time.sleep(0.1)

    def args(self) -> list[tuple[object, object]]:
        """The stand-in fast-map's calls, in order, each its HEAD and arguments."""
        return [(c["head"], c["args"]) for c in self.calls()]

    def calls(self) -> list[dict[str, object]]:
        """The stand-in fast-map's calls, in order."""
        return [json.loads(x) for x in lines(self.log)]

    def said(self) -> list[str]:
        """Each message Herdr delivered to the director."""
        prompts = lines(self.herdr / "prompts")
        return [x.split("\t", 1)[1] for x in prompts if x.startswith(DIRECTOR)]

    def record(self) -> dict[str, dict[str, object] | None]:
        return json.loads((self.maps / "build.json").read_text())

    def trees(self) -> list[str]:
        """The target clone's worktrees: its main one alone once every scratch one is removed."""
        out = self.s.git(self.t, "worktree", "list", "--porcelain")
        return [x for x in out.split("\n") if x.startswith("worktree ")]


class Turns:
    """Every fast-run turn of the box (fast_runs, the kit's gate-budget.toml) in the state dir
    STATE held, as live fast runs hold them (tests/gate/heavy_slot.py), until release."""

    def __init__(self, state: Path) -> None:
        budget = tomllib.loads((ROOT / "gate-budget.toml").read_text())
        n = int(budget["fast_runs"])
        slots = state / "octo-feather" / "slots"
        self.held = [(slots / f"fast-{i}.lock").open("a") for i in range(n)]
        for f in self.held:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def release(self) -> None:
        for f in self.held:
            f.close()


def started(w: World, r: Ran, m: str) -> None:
    """R's step 5 line says the clone's job started for M: its unit, the first such line's, is
    w.unit from then on, and every later one names that same unit."""
    line = w.step5(r)
    pattern = re.escape(STEP5).replace(re.escape("{unit}"), f"({re.escape(UNIT)}\\S+)")
    pattern = pattern.replace(re.escape("{maps}"), re.escape(str(w.maps)))
    pattern = pattern.replace(re.escape("{top}"), re.escape(str(w.t)))
    got = re.fullmatch(pattern.replace(re.escape("{m}"), m[:12]), line)
    assert got, f"want the job started for {m[:12]}: {r.out}"
    w.unit = w.unit or got[1]
    assert got[1] == w.unit, f"another unit than {w.unit}: {line}"


def after_merge(s: Scratch) -> None:
    w = World(s)
    m1, m2, m3, *_ = w.m
    turns = Turns(w.state)
    try:
        started(w, w.post_merge(7), m1)
        assert not (w.maps / f"{m1}.json").exists(), "the routine waited for the map"
        r = w.post_merge(8, word="queued")
        want = (
            f"step 5 coverage map: queued: coverage map: queued: {m2[:12]}, after unit {w.unit}'s"
        )
        lever = NO_LEVER.format(top=w.t, m=m2[:12])
        assert w.step5(r) == f"{want} build of {m1[:12]}{lever}", r.out
        r = w.post_merge(9, word="queued")
        want = (
            f"step 5 coverage map: queued: coverage map: queued: {m3[:12]}, after unit {w.unit}'s"
        )
        gone = f", replacing queued {m2[:12]}, never mapped"
        lever = NO_LEVER.format(top=w.t, m=m3[:12])
        assert w.step5(r) == f"{want} build of {m1[:12]}{gone}{lever}", r.out
        w.waiting()  # the job says it waits for a turn: every turn is still held
        assert w.calls() == [], f"a build ran while every fast-run turn was held: {w.calls()}"
    finally:
        turns.release()
    w.ended(1)
    calls = w.calls()
    assert [c["head"] for c in calls] == [m1, m3], calls
    for c in calls:
        assert c["args"] == ["--since-newest"], calls
        assert c["nice"] == 19, f"want the lowest priority: {calls}"
        assert c["top"] != str(w.t), f"built in the checkout, not a scratch worktree: {calls}"
    assert (w.maps / f"{m1}.json").is_file(), sorted(p.name for p in w.maps.iterdir())
    assert (w.maps / f"{m3}.json").is_file(), sorted(p.name for p in w.maps.iterdir())
    assert not (w.maps / f"{m2}.json").exists(), "the replaced merge was mapped"
    rec = w.record()
    assert (rec["running"], rec["queued"]) == (None, None), rec
    last = rec["last"] or {}
    assert (last.get("merge"), last.get("result")) == (m3, "ok"), rec
    assert len(w.trees()) == 1, w.trees()
    assert w.said() == [], w.said()


FULL: list[str] = []  # a full build's arguments (the stand-in's calls)
REMAP = ["--since-newest"]  # a re-map's


def outrun(w: World, mono: Monotonic, n: int, m: str, at: float) -> None:
    """PR N's full build of M outruns its cap: the units' monotonic clock moved to AT while it
    runs; then its unit ends."""
    slow = w.log.parent / (w.log.name + ".slow")
    slow.touch()
    started(w, w.post_merge(n), m)
    w.building(m)
    slow.unlink()  # the re-map after it ends at once
    mono.at(at)
    w.ended(n - 6)


def owed(w: World, m: str, told: list[str]) -> None:
    """M's map written by the re-map after its full build ran out of its cap, the record keeping
    B's full map and holding the full build owed, and the director told once for each merge of
    TOLD, in order, each message naming why."""
    assert (w.maps / f"{m}.json").is_file(), f"the re-map wrote no map for {m[:12]}"
    rec = w.record()
    sys.stdout.write(f"# the build record\n{json.dumps(rec, indent=1)}\n")
    assert (rec["full"] or {}).get("merge") == w.b, f"the last full map changed: {rec}"
    last = rec["last"] or {}
    assert (rec["owed"] or {}).get("merge") == m, f"no full build owed: {rec}"
    assert (last.get("merge"), last.get("result"), last.get("full")) == (m, "ok", False), rec
    assert "the wall cap, 60 s, reached" in str(last.get("ran_out")), rec
    said = w.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == len(told), f"want one message for each of {told}: {said}"
    for x, got in zip(told, said, strict=True):
        n = 7 + w.m.index(x)
        want = f"coverage map full build for {x[:12]} (lane gh{n}, PR #{n}) ran out of its cap: "
        assert got.startswith(want), said
        for why in ("the wall cap, 60 s, reached", "was built ", "re-mapped onto the newest"):
            assert why in got, f"want {why!r}: {said}"


def full_daily(s: Scratch) -> None:
    w = World(s, age=25 * 3600)
    mono = Monotonic(s)  # each full build's stopwatch: its cap reached only when the test moves it
    m1, m2, m3, m4, m5 = w.m
    outrun(w, mono, 7, m1, 61)
    assert w.args() == [(m1, FULL), (m1, REMAP)], w.calls()
    owed(w, m1, [m1])
    outrun(w, mono, 8, m2, 122)  # tried again, outrun again: no second message
    assert w.args()[2:] == [(m2, FULL), (m2, REMAP)], w.calls()
    owed(w, m2, [m1])
    then = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2, hours=1)
    clock(s, then.isoformat(timespec="seconds"))  # two more days owed
    outrun(w, mono, 9, m3, 183)
    owed(w, m3, [m1, m3])
    started(w, w.post_merge(10), m4)  # the full build ends within its cap
    w.ended(4)
    started(w, w.post_merge(11), m5)
    w.ended(5)
    assert w.args()[6:] == [(m4, FULL), (m5, REMAP)], w.calls()
    rec = w.record()
    assert (rec["full"] or {}).get("merge") == m4, rec
    assert rec["owed"] is None, f"still owed after a full build ended: {rec}"
    assert len(w.said()) == 2, w.said()
    for c in w.calls():
        assert not Path(str(c["tmp"])).exists(), f"a build's TMPDIR left: {c}"
    assert len(w.trees()) == 1, w.trees()


def build_failed(s: Scratch) -> None:
    w = World(s)
    m1, m2, m3, *_ = w.m
    before = sorted(p.name for p in w.maps.iterdir())
    (w.log.parent / (w.log.name + ".fail")).touch()
    started(w, w.post_merge(7), m1)
    w.ended(1)
    assert [c["head"] for c in w.calls()] == [m1], w.calls()
    (w.log.parent / (w.log.name + ".slow")).touch()
    limit = s.root / "limit"
    started(w, w.post_merge(8, FAKE_SYSTEMD_LIMIT_AT=str(limit)), m2)
    w.building(m2)
    limit.touch()  # killed at its limit while building
    w.ended(2)
    rec = w.record()
    assert (rec["last"] or {}).get("result") == "failed", rec
    limit = s.root / "limit-9"
    turns = Turns(w.state)
    try:
        started(w, w.post_merge(9, FAKE_SYSTEMD_LIMIT_AT=str(limit)), m3)
        w.waiting()
        limit.touch()  # killed at its limit while still waiting for a turn
        w.ended(3)
    finally:
        turns.release()
    assert [c["head"] for c in w.calls()] == [m1, m2], f"a build ran with no turn: {w.calls()}"
    maps = sorted(p.name for p in w.maps.iterdir() if p.suffix == ".json")
    assert set(maps) == {f"{w.b}.json", "build.json"}, f"maps changed: {before} -> {maps}"
    said = w.said()
    sys.stdout.write("# the director's messages\n" + "\n".join(said) + "\n")
    assert len(said) == 3, said
    assert said[0].startswith(f"coverage map build for {m1[:12]} (lane gh7, PR #7) failed: "), said
    assert "just fast-map --since-newest exit 1, no map written" in said[0], said
    assert said[1].startswith(f"coverage map build for {m2[:12]} (lane gh8, PR #8) failed: "), said
    assert f"unit {w.unit} ended timeout (killed TERM) while building" in said[1], said
    want = f"coverage map job for {m3[:12]} (lane gh9, PR #9) never got a fast-run turn before "
    assert said[2].startswith(want), said
    assert "failed" not in said[2], said
    assert "while building" not in said[2], said
    for x in said:
        assert "the previous map stays the one just fast selects from" in x, said
    rec = w.record()
    assert (rec["running"], rec["queued"]) == (None, None), rec
    assert (rec["last"] or {}).get("result") == "no turn", rec
    assert len(w.trees()) == 1, w.trees()


if __name__ == "__main__":
    main(after_merge, full_daily, build_failed)
