"""The scenarios of tests/gate/kit/test_lane_relay_carry.py (its items), this file their command
(testkit.main): `octo-feather-lane relay PR HEAD --approved J` from the director's pane carries the
approval of J across a resolution the kit checks, an eval repin and the lane's own merges, and
refuses naming the commit and each condition that fails, nothing recorded (spec issue-lifecycle
#gates-merge-guard, #acceptance-merge-guard-resolution-carry, -resolution-refused, -repin,
-lane-merge; the rule: `octo-feather-lane --help`, relay), offline: the testkit's gh answers only
real gh's recorded answers, unmodified (testkit/recordings/relay-carry-1607.json, one group per
head, recorded by testkit/capture.py from testkit/scenarios/relay-carry-1607-*.json).

The real case (#1607), on 0xTomDaniel/octo-feather-realcase (public, throwaway content): base
branch BASE (B: app.py, notes.txt, the spec call log CALLS, qc.toml pinning its one demo to run
RUN1, and the check workflow, red only on the head branch RED; then BN, main's change to
notes.txt; then B2, main's line 1 of app.py and a call of its own, both in conflict with the
lane), PR #84 on LANE (the lane's code J0, then J, the approved head) and PR #85 on RED (LANE_PR,
RED_PR), each closed and every branch deleted once recorded. Each head was force-pushed to
LANE in turn and the PR read there, one group per head; each reviewed merge's clear `verdict
--resolution` comment posted on its PR:
  m   M, B2 merged into J, the resolution keeping the lane's line 1 and both calls (reviewed)
  m1  M1, the same with line 15 changed too, outside any conflict (reviewed)
  m2  M2, the same resolution as M, never reviewed
  m3  M3 on RED, the same resolution as M (reviewed), CI red there
  m4  M4, the same with a spec call added inside the conflicted region (reviewed)
  p   P, J's eval repin: qc.toml's demo moved to the stored run RUN2, its evidence as
      `octo-feather-qa --analyze <RUN2> --evidence` prints it (Smoke: and Removed: filled)
  p2  P2, the same repin that also changes the demo's covers
  l   L, the lane's landing of a worker branch from J0 that merged BN cleanly (W1), then J (W2)
  l2  L2, the same with the worker's own commit X between W1 and its merge of J
The scratch repo (build) rebuilds those commits byte for byte (GIT_ENV), and is the lane's
checkout; the state dir holds the lane record naming the PR and director.toml, each relay run
from the director's pane with a full gate pass recorded at its head.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from collections.abc import Callable

    from testkit import Ran

L = kit("octo-feather-lane")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "relay-carry-1607.json"
REPO = "0xTomDaniel/octo-feather-realcase"
BASE, LANE, RED = "gh1535-1607-base", "gh1535-1607-lane", "gh1535-1607-red"
LANE_PR, RED_PR = 84, 85
DIRECTOR = "zd1:p1"
CALLS = "docs/specs/demo.calls.jsonl"
# The eval store the relay reads (OCTO_FEATHER_QA_DIR): one real stored run, RUN2, of CASE
# (tests/fixtures/qa-open-record, qa_pinned_opens.py's); RUN1 the run the base pins, not stored.
QA = Path(__file__).resolve().parents[2] / "fixtures" / "qa-open-record"
CASE = "supervisor-ticket-skills/missed-skill-sent-back"
RUN1, RUN2 = "20261207T100000Z-aaaaaa", "20261203T012118Z-57469b"
DATE = "2026-12-07T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
WORKFLOW = f"""name: check
on:
  pull_request:
jobs:
  check:
    runs-on: ubuntu-24.04
    steps:
      - run: test "${{{{ github.head_ref }}}}" != {RED}
"""


def call(at: str, anchor: str) -> str:
    """A clarifying spec call's log line (scripts/octo-feather-spec-status, the call log)."""
    return json.dumps({"at": at, "kind": "clarifies", "anchors": [anchor], "note": "n"}) + "\n"


C0 = call("2026-12-07T00:00:00Z", "a")
X = call("2026-12-07T01:00:00Z", "lane")  # the lane's call
Y = call("2026-12-07T02:00:00Z", "main")  # main's
Z = call("2026-12-07T03:00:00Z", "resolution")  # one the resolution adds


def qc_toml(run: str, covers: str = '["app.py"]', note: str = "") -> str:
    return (
        f'format = 2\n\n[entry]\ncommand = "sh"\n\n[services]\n\n[fixture]\n\n[values]\n\n'
        f"# The pinned run's evidence: {note or 'none'}.\n"
        f'[demo."demo#acceptance-a"]\ncommand = "octo-feather-qa --verdict {run}/{CASE}"\n'
        f"covers = {covers}\n"
    )


def app(**lines: str) -> str:
    """app.py: lines 1 to 20, each its number unless LINES (l<n>=text) sets it."""
    return "".join(f"{lines.get(f'l{i}', str(i))}\n" for i in range(1, 21))


def filled(block: str) -> str:
    """BLOCK, the evidence `octo-feather-qa --analyze <RUN2> --evidence` prints, its Smoke: and
    Removed: stubs filled, as a repin's evidence file holds it."""
    out: list[str] = []
    for ln in block.splitlines(keepends=True):
        if ln.startswith("Smoke: "):
            ln = f"Smoke: none: no role or skill changed; run {RUN2} repinned\n"  # noqa: PLW2901
        elif ln.startswith("Removed: "):
            ln = f"Removed: the pin of run {RUN1}\n"  # noqa: PLW2901
        out.append(ln)
    return "".join(out)


def build(git: Callable[..., str], r: Path, evidence: str) -> dict[str, str]:
    """The real case's commits (the docstring) rebuilt in a new repo R by GIT (git ARGS in R, its
    stdout), EVIDENCE the evidence block octo-feather-qa prints for RUN2: {name: sha}; BASE at B2,
    LANE at J, RED at M3."""
    h: dict[str, str] = {}

    def commit(name: str, msg: str, parents: list[str], files: dict[str, str]) -> str:
        if parents:
            git("checkout", "-q", "-f", "--detach", parents[0])
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text)
        git("add", "-A")
        tree = git("write-tree")
        ps = [x for p in parents for x in ("-p", p)]
        h[name] = git("commit-tree", tree, *ps, "-m", msg)
        git("checkout", "-q", "-f", "--detach", h[name])
        return h[name]

    git("init", "-q", "-b", BASE)
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git("config", k, v)
    commit(
        "b",
        "base",
        [],
        {
            "app.py": app(),
            "notes.txt": "notes\n",
            CALLS: C0,
            "qc.toml": qc_toml(RUN1),
            ".github/workflows/check.yml": WORKFLOW,
        },
    )
    commit("bn", "main: notes", [h["b"]], {"notes.txt": "notes\nmain\n"})
    commit("b2", "main: line 1 and a call", [h["bn"]], {"app.py": app(l1="main"), CALLS: C0 + Y})
    commit(
        "j0",
        "feat: the lane's line 1 and call",
        [h["b"]],
        {"app.py": app(l1="lane"), CALLS: C0 + X},
    )
    commit("j", "feat: the lane's line 10", [h["j0"]], {"app.py": app(l1="lane", l10="lane ten")})
    main_notes = {"notes.txt": "notes\nmain\n"}
    resolved = {"app.py": app(l1="lane", l10="lane ten"), CALLS: C0 + X + Y} | main_notes
    for name, msg, extra in (
        ("m", "Merge main, conflict resolved", {}),
        (
            "m1",
            "Merge main, resolved, line 15 too",
            {"app.py": app(l1="lane", l10="lane ten", l15="x")},
        ),
        ("m2", "Merge main, resolved, no review", {}),
        ("m3", "Merge main, resolved, CI red", {}),
        ("m4", "Merge main, resolved, a call added", {CALLS: C0 + X + Y + Z}),
    ):
        commit(name, msg, [h["j"], h["b2"]], resolved | extra)
    ev = f"evidence/{RUN2}.md"
    repin = {"qc.toml": qc_toml(RUN2, note=ev), ev: filled(evidence)}
    commit("p", f"evals(qc): repin the demo to run {RUN2}; evidence", [h["j"]], repin)
    covers = {"qc.toml": qc_toml(RUN2, '["app.py", "notes.txt"]', ev)}
    commit(
        "p2", f"evals(qc): repin the demo to run {RUN2}, covers notes too", [h["j"]], repin | covers
    )
    lane_j = {"app.py": app(l1="lane", l10="lane ten")}
    w1 = commit("w1", "Merge main (bn) into the worker", [h["j0"], h["bn"]], main_notes)
    commit("w2", "Merge lane tip j into the worker", [w1, h["j"]], lane_j)
    commit("l", "Merge branch 'worker' into the lane", [h["j"], h["w2"]], main_notes)
    commit("x", "feat: worker code", [w1], {"w.py": "w\n"})
    commit("w2x", "Merge lane tip j into the worker", [h["x"], h["j"]], lane_j)
    commit(
        "l2",
        "Merge branch 'worker' into the lane",
        [h["j"], h["w2x"]],
        main_notes | {"w.py": "w\n"},
    )
    git("branch", "-f", BASE, h["b2"])
    git("branch", "-f", LANE, h["j"])
    git("branch", "-f", RED, h["m3"])
    git("checkout", "-q", "-f", LANE)
    return h


class World:
    """S's lane checkout (build), origin's BASE at B2, the lane records and the director's pane."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        self.st = s.root / "xdg" / "octo-feather"
        s.env |= {
            "XDG_STATE_HOME": str(self.st.parent),
            "OCTO_FEATHER_QC_DIR": str(s.root / "qc"),
            "OCTO_FEATHER_QA_DIR": str(QA),
        }
        self.r.mkdir()
        made = s.run(
            [kit("octo-feather-qa"), "--analyze", str(QA / RUN2), "--evidence"], cwd=s.root
        )

        def git(*a: str) -> str:
            return s.run(["git", "-C", str(self.r), *a], env=GIT_ENV).out

        self.h = build(git, self.r, made.out + "\n")
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", self.h["b2"])
        (self.st / "lanes").mkdir(parents=True)
        for lane, pr in (("gh1607", LANE_PR), ("gh1608", RED_PR)):
            (self.st / "lanes" / f"{lane}.toml").write_text(
                f'supervisor = "zs1:p1"\nrepository = "{REPO}"\nissue = "{lane}"\npr = {pr}\n'
                'goal = "g"\nstarted_at = "2026-12-07T00:00:00Z"\n'
            )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')

    def relay(self, want: int, at: str) -> Ran:
        """`relay PR <head AT> --approved J` from the director's pane, the lane checkout at that
        head with its full gate pass recorded, and gh's tape at head AT."""
        head, pr = self.h[at], RED_PR if at == "m3" else LANE_PR
        self.s.git(self.r, "checkout", "-q", "--detach", head)
        self.s.run(
            [kit("octo-feather-gate"), "record", "--reason", "lane final head", "--seconds", "1"],
            cwd=self.r,
        )
        tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
        self.s.gh.store("tape.json", tapes[at])
        (self.s.gh.dir / "log").write_text("")  # each tape's call count starts afresh
        args = ["relay", str(pr), head, "--approved", self.h["j"]]
        r = self.s.run([L, *args], want=want, cwd=self.r, env={"HERDR_PANE_ID": DIRECTOR})
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r

    def relays(self) -> list[dict[str, object]]:
        log = self.st / "director.handoffs.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [x for x in rows if x.get("kind") == "relay"]

    def carried(self, at: str) -> str:
        """The carried line of the relay at AT, recorded."""
        n = len(self.relays())
        r = self.relay(0, at)
        line = r.out.splitlines()[1]
        j, h = self.h["j"][:12], self.h[at][:12]
        assert line.startswith(f"approved head: {j} (--approved), carried: {j} to {h}: "), r.out
        assert len(self.relays()) == n + 1, self.relays()
        assert self.relays()[-1]["head"] == self.h[at], self.relays()
        return line

    def refused(self, at: str, *said: str) -> str:
        """The refusal of the relay at AT, naming each of SAID, nothing recorded."""
        n = len(self.relays())
        r = self.relay(1, at)
        j, h = self.h["j"][:12], self.h[at][:12]
        assert f"at {h}: the approval of {j} (--approved) does not carry, nothing recorded" in r.err
        for x in said:
            assert x in r.err, (x, r.err)
        assert len(self.relays()) == n, self.relays()
        return r.err


def resolution_carry(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-resolution-carry: `relay PR M --approved J`
    recorded, its proof naming the merge M and its resolution's clear verdict."""
    w = World(s)
    line = w.carried("m")
    m = w.h["m"][:12]
    assert f"resolution of merge {m} (" in line, line
    assert f"reviewed clear: https://github.com/{REPO}/pull/{LANE_PR}#issuecomment-" in line, line
    assert "gate, CI and qc green on" in line, line


# M1's resolution outside its conflict, as `git show --remerge-diff M1` prints it: line 15's
# `15` (line 19 of git's automatic merge, its conflict markers above it) made `x`
M1_LINES = (
    "- numbered in git's automatic merge, + in the merge): app.py (outside its conflicts): "
    "app.py:19 -15; app.py:15 +x"
)


def resolution_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-resolution-refused: at M1 (a line changed outside
    the conflict, named with its commit, file, numbers and text), M2 (no review of its
    resolution), M3 (CI red) and M4 (a spec call added) each relay refused, naming the merge and
    that condition alone, nothing recorded."""
    w = World(s)
    for at, n, what in (
        ("m1", 1, f"`git show --remerge-diff {w.h['m1'][:12]}`: {M1_LINES}"),
        ("m2", 2, "no clear review of its resolution"),
        ("m3", 3, "CI not green on"),
        ("m4", 4, "spec call demo"),
    ):
        err = w.refused(at, f"resolved main merge {w.h[at][:12]} ", f"condition {n} fails: ")
        assert what in err, (what, err)
        others = [k for k in (1, 2, 3, 4) if k != n and f"condition {k} fails" in err]
        assert not others, (at, others, err)


def repin(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-repin: `relay PR P --approved J` recorded, its proof
    naming the repin P; `relay PR P2 --approved J` refused naming P2 and its covers."""
    w = World(s)
    line = w.carried("p")
    ev = f"evidence evidence/{RUN2}.md (run {RUN2})"
    assert f"eval repin {w.h['p'][:12]} moves qc's demos to run {RUN2}, {ev}" in line, line
    p2 = w.h["p2"][:12]
    w.refused("p2", f"commit {p2} ", "demo 'demo#acceptance-a' changes covers")


def lane_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-lane-merge: `relay PR L --approved J` recorded, its
    proof naming the worker's merge of main W1 and the merges W2 and L; `relay PR L2 --approved J`
    refused naming the worker's commit X."""
    w = World(s)
    line = w.carried("l")
    h = {k: v[:12] for k, v in w.h.items()}
    assert f"clean merge of main {h['w1']}: lane hunks identical" in line, line
    assert f"lane merge {h['w2']}, git's own merge" in line, line
    assert f"lane merge {h['l']}, git's own merge" in line, line
    w.refused(
        "l2", f"commit {h['x']} 'feat: worker code'", f"  {h['x']} commit 'feat: worker code'"
    )


if __name__ == "__main__":
    main(resolution_carry, resolution_refused, repin, lane_merge)
