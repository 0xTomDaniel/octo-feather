"""The scenarios of tests/gate/kit/test_lane_relay_carry.py (its items), this file their command
(testkit.main): the owner's answer merge at J carries to a later head across a resolution the kit
checks, an eval repin and the lane's own merges, proved by `octo-feather-lane merge` itself, and the
merge goes ahead; a head that does not carry is refused naming the commit and each condition that
fails, the PR left open, raising no merge ask at that head, whose merge ask check fails (each
PR's body BODY: no full pass) (spec issue-lifecycle #gates-merge-guard, #gates-merge-guard-owner,
#acceptance-merge-guard-resolution-carry, -resolution-refused, -repin, -lane-merge; the rule:
`octo-feather-lane --help`, merge), offline: the testkit's gh answers only real gh's recorded
answers, unmodified (TAPES, one group per head), git's origin the realcase's objects after the
merges (BUNDLE).

The real case (#1607, again for #1790), on 0xTomDaniel/octo-feather-realcase (public, throwaway
content): base branch BASE (B: app.py, notes.txt, the spec call log CALLS, qc.toml pinning its one
demo to run RUN1, and the check workflow, red only on the head branch RED; then BN, main's change
to notes.txt; then B2, main's line 1 of app.py and a call of its own, both in conflict with the
lane), the lane's code J0, then J, the head the owner answered merge at. C2 and CN, B2 and BN each
with the workflow also run on a push (so the merge's post-merge step 2 sees a push run), are the
bases the merging PRs merge into. Each reviewed merge's clear `verdict --resolution` comment on its
PR:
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
The PRs (LANES: each lane's PR, parent issue, base and head branch): #84 on LANE into BASE at B2
(m1, m2, m4), #85 on RED (m3), #109 into BASE-m at C2 (m, merged), #106 into BASE-p at CN (p2, then
p, merged), #107 into BASE-l at CN (l2, then l, merged); every PR's body the tier 3 merge ask BODY
(an `Owner decision:` line). The scratch repo (build) rebuilds those commits byte for byte
(GIT_ENV), on the lane's base, its lane worktree on the lane's branch at the head, a full gate pass
recorded there; the state dir holds the lane records, director.toml and each lane's owner's answer
merge at J on record as input, its `answered` line as the inbox writes it, no forge call
(testkit/owner_answer.py answered: the carry, not the answer, is the subject).

Recorded (2026-12-17) by this file's own run (testkit/recorder.py): OCTO_FEATHER_RECORD set, and
OCTO_FEATHER_RECORD_AT a command run before each merge with the head's sha, the scratch repo, the
lane's branch and PR, which force-pushes that head to the branch, waits until the PR reads it and
its checks completed. Order: m1 to m4 in one run (since split into resolution_refused and
resolution_refused_ci), resolution_carry (m), repin (p2, p), lane_merge (l2, l); then `recorder.py
<TAPES> <group> <log> <about>` per group; then BUNDLE, `git bundle create` of BASE-m, BASE-p and
BASE-l fetched from the realcase. Before it, by hand
with gh and git: the bases and branches pushed, #84 and #85 (closed by #1607's recording) reopened
at their last heads, #106, #107 and #109 opened, every body set to BODY, the lanes' issues opened,
M's verdict comment copied from #84 to #109. A first try at m merged #84 into BASE, whose workflow
then ran on no push (step 2 stopped); hence C2, CN and #109.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

from herdr_messaging import ASSETS, agent
from testkit import Scratch, detached, kit, main, recorder, systemd_run, unroute
from testkit.owner_answer import answered

if TYPE_CHECKING:
    from collections.abc import Callable

    from testkit import Ran

L = kit("octo-feather-lane")
TAPES = Path(__file__).parent / "testkit" / "recordings" / "owner-carry-1607.json"
BUNDLE = TAPES.with_suffix(".bundle")
REPO = "0xTomDaniel/octo-feather-realcase"
BASE, LANE, RED = "gh1535-1607-base", "gh1535-1607-lane", "gh1535-1607-red"
LANE_PR, RED_PR, P_PR, L_PR, M_PR = 84, 85, 106, 107, 109
# Each lane: its PR, its parent issue on the realcase, its base branch and its head branch.
LANES = {
    "gh1607": (LANE_PR, 102, BASE, LANE, "b2"),
    "gh1608": (RED_PR, 103, BASE, RED, "b2"),
    "gh1609": (P_PR, 104, f"{BASE}-p", f"{LANE}-p", "cn"),
    "gh1610": (L_PR, 105, f"{BASE}-l", f"{LANE}-l", "cn"),
    "gh1611": (M_PR, 108, f"{BASE}-m", f"{LANE}-m", "c2"),
}
SUP, DIRECTOR = "zs1:p1", "zd1:p1"
WHY = "Owner decision: the realcase's tier 3 ask (recorded for #1790)"
BODY = f"## Merge ask\n\nBuilt: none\nFailed: none\n{WHY}\n"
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
    on_push = {
        ".github/workflows/check.yml": WORKFLOW.replace(
            "  pull_request:\n", "  pull_request:\n  push:\n"
        )
    }
    commit("c2", "ci: check on push too", [h["b2"]], on_push)
    commit("cn", "ci: check on push too", [h["bn"]], on_push)
    git("branch", "-f", BASE, h["b2"])
    git("branch", "-f", LANE, h["j"])
    git("branch", "-f", RED, h["m3"])
    git("checkout", "-q", "-f", BASE)
    return h


class World:
    """S's world: the scratch repo (build) on the lane's base, origin's bases (LANES), a lane
    worktree, the lane records, the director's and supervisors' panes (Herdr's stand-in), a scratch
    kit install, and each lane's owner's answer merge at J on record."""

    def __init__(self, s: Scratch, *answered_on: str) -> None:
        """ANSWERED_ON: the lanes whose owner's answer at J is on record (input)."""
        self.s, self.r, self.wt = s, s.root / "repo", s.root / "wt"
        unroute(s)
        self.recording = recorder.use(s)
        st = s.root / "state"
        self.st = st / "octo-feather"
        (self.st / "lanes").mkdir(parents=True)
        for name, (pr, issue, *_) in LANES.items():
            (self.st / "lanes" / f"{name}.toml").write_text(
                f'supervisor = "{SUP}"\nrepository = "{REPO}"\nissue = "gh{issue}"\npr = {pr}\n'
                'goal = "g"\nstarted_at = "2026-12-07T00:00:00Z"\n'
            )
        (self.st / "director.toml").write_text(f'pane = "{DIRECTOR}"\n')
        herdr = s.root / "herdr"
        herdr.mkdir()
        agents = {SUP: agent(SUP, "gh1607", "idle")}
        (herdr / "agents.json").write_text(json.dumps(agents))
        ki = s.root / "kit"
        s.run(["git", "init", "-q", "-b", "main", str(ki)])
        s.git(ki, "remote", "add", "origin", "https://github.com/0xTomDaniel/octo-feather.git")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t")):
            s.git(ki, "config", k, v)
        s.run(["git", "-C", str(ki), "commit", "-q", "--allow-empty", "-m", "kit"])
        s.env |= {
            "XDG_STATE_HOME": str(st),
            "OCTO_FEATHER_QC_DIR": str(s.root / "qc"),
            "OCTO_FEATHER_QA_DIR": str(QA),
            "OCTO_FEATHER_KIT_INSTALL": str(ki),
            "FAKE_HERDR": str(herdr),
            "PATH": f"{ASSETS}{os.pathsep}{s.env['PATH']}",
        } | GIT_ENV
        self.r.mkdir()
        made = s.run(
            [kit("octo-feather-qa"), "--analyze", str(QA / RUN2), "--evidence"], cwd=s.root
        )

        def git(*a: str) -> str:
            return s.run(["git", "-C", str(self.r), *a], env=GIT_ENV).out

        self.h = build(git, self.r, made.out + "\n")
        systemd_run(s)  # merge's detached routine runs in a unit of the stand-in's
        origin = f"https://github.com/{REPO}.git" if self.recording else str(BUNDLE)
        s.git(self.r, "remote", "add", "origin", origin)
        if not self.recording:  # GitHub's merge commits, fetched after the recording
            s.git(self.r, "fetch", "-q", "origin")
            s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"  # every run list read now: one tape call each
        for _, _, base, _, at in LANES.values():
            s.git(self.r, "update-ref", f"refs/heads/{base}", self.h[at])
            s.git(self.r, "update-ref", f"refs/remotes/origin/{base}", self.h[at])
        s.git(self.r, "worktree", "add", "-q", "--detach", str(self.wt), self.h["j"])
        self.aid = {
            name: answered(self.st, name, pr, issue, self.h["j"], REPO, WHY)
            for name, (pr, issue, *_) in LANES.items()
            if name in answered_on
        }

    def merge(self, want: int, name: str, at: str) -> Ran:
        """`merge <lane NAME's PR> <head AT>` in the lane worktree on its branch at that head, its
        full gate pass recorded there, the checkout on the lane's base; gh's tape at head AT
        (recording: the head pushed, OCTO_FEATHER_RECORD_AT)."""
        pr, _, base, branch, _ = LANES[name]
        head = self.h[at]
        self.s.git(self.r, "checkout", "-q", base)
        self.s.git(self.wt, "checkout", "-q", "-B", branch, head)
        self.s.run(
            [kit("octo-feather-gate"), "record", "--reason", "lane final head", "--seconds", "1"],
            cwd=self.wt,
        )
        if self.recording:
            recorder.group(self.s, at)
            push = os.environ["OCTO_FEATHER_RECORD_AT"]
            subprocess.run([push, head, str(self.r), branch, str(pr)], check=True)
        else:
            tapes = cast("dict[str, list[dict[str, object]]]", json.loads(TAPES.read_text()))
            self.s.gh.store("tape.json", tapes[at])
            (self.s.gh.dir / "log").write_text("")  # each tape's call count starts afresh
        args = ["merge", str(pr), head, "--repo", REPO]
        r = detached(
            self.s, args, self.s.run([L, *args], want=want, cwd=self.wt, env={"HERDR_PANE_ID": SUP})
        )
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r

    def carried(self, name: str, at: str) -> str:
        """The merge of lane NAME at AT gone ahead on the owner's answer at J carried: its proof
        line; merged at AT."""
        pr = LANES[name][0]
        r = self.merge(0, name, at)
        j, h = self.h["j"][:12], self.h[at][:12]
        said = f"owner carried: the owner's answer merge (ask {self.aid[name]}) of PR #{pr} at {j} carries to {h}: "  # noqa: E501
        line = next((x for x in r.out.splitlines() if x.startswith(said)), "")
        assert line, r.out
        assert f"merged: PR #{pr} at head {h} (lane {name})" in r.out.splitlines(), r.out
        if not self.recording:
            want = f"pr merge {pr} --merge --match-head-commit {self.h[at]} -R {REPO}"
            assert [x for x in self.s.gh.log() if x.startswith("pr merge")] == [want]
        return line

    def refused(self, name: str, at: str, *said: str) -> str:
        """The merge of lane NAME at AT refused, naming the owner's answer at J, the head given and
        each of SAID, its PR left open, no merge ask raised at AT (its merge ask check fails)."""
        pr = LANES[name][0]
        r = self.merge(1, name, at)
        j, h = self.h["j"][:12], self.h[at][:12]
        allows = f"the owner's answer merge (ask {self.aid[name]}) on record allows head {j}, the merge was given head {h}"  # noqa: E501
        assert allows in r.err, r.err
        assert f"nothing merged, PR #{pr} stays open; its merge waits for the owner" in r.err
        # its merge ask check fails at that head (each PR's body BODY), so no ask is raised there
        none = f"inbox: no ask raised in the owner's inbox: the merge ask at {h} fails ("
        assert none in r.err, r.err
        assert "inbox: merge ask " not in r.err, r.err
        for x in said:
            assert x in r.err, (x, r.err)
        if not self.recording:
            assert not [x for x in self.s.gh.log() if x.startswith("pr merge")], self.s.gh.log()
        return r.err


def resolution_carry(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-resolution-carry: `merge 84 M`, the owner's answer
    at J on record: it goes ahead, its proof naming the merge M and its resolution's clear
    verdict."""
    w = World(s, "gh1611")
    line = w.carried("gh1611", "m")
    m = w.h["m"][:12]
    assert f"resolution of merge {m} (" in line, line
    assert f"reviewed clear: https://github.com/{REPO}/pull/{M_PR}#issuecomment-" in line, line
    assert "gate, CI and qc green on" in line, line


# M1's resolution outside its conflict, as `git show --remerge-diff M1` prints it: line 15's
# `15` (line 19 of git's automatic merge, its conflict markers above it) made `x`
M1_LINES = (
    "- numbered in git's automatic merge, + in the merge): app.py (outside its conflicts): "
    "app.py:19 -15; app.py:15 +x"
)


def refusals(w: World, *ats: str) -> list[str]:
    """The merges at ATS (of M1 to M4) each refused, naming the merge and the one condition it
    fails (CONDITIONS), its PR open, no ask raised at that head (World.refused)."""
    errs: list[str] = []
    for at in ats:
        n, what = CONDITIONS[at]
        what = what.replace("<m1>", w.h["m1"][:12])
        name = "gh1608" if at == "m3" else "gh1607"
        err = w.refused(name, at, f"resolved main merge {w.h[at][:12]} ", f"condition {n} fails: ")
        assert what in err, (what, err)
        others = [k for k in (1, 2, 3, 4) if k != n and f"condition {k} fails" in err]
        assert not others, (at, others, err)
        errs.append(err)
    return errs


CONDITIONS = {
    "m1": (1, f"`git show --remerge-diff <m1>`: {M1_LINES}"),
    "m2": (2, "no clear review of its resolution"),
    "m3": (3, "CI not green on"),
    "m4": (4, "spec call demo"),
}


def resolution_refused(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-resolution-refused: `merge 84 M1` (a line changed
    outside the conflict, named with its commit, file, numbers and text), `merge 84 M2` (no review
    of its resolution) and `merge 84 M4` (a spec call added), the owner's answer at J on record:
    each refused (refusals)."""
    w = World(s, "gh1607")
    refusals(w, "m1", "m2", "m4")


def resolution_refused_ci(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-resolution-refused: `merge 85 M3` (CI red), the
    owner's answer at J on record: refused (refusals), no ask raised for a head whose checks are
    red."""
    (err,) = refusals(World(s, "gh1608"), "m3")
    gaps = err.split("inbox: no ask raised in the owner's inbox: ", 1)[1].split("\n", 1)[0]
    assert "Checks: failing on head " in gaps, gaps


def repin(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-repin: `merge <P's PR> P2`, the owner's answer at J
    on record: refused naming P2 and its covers; then `merge <P's PR> P`: it goes ahead, its proof
    naming the repin P."""
    w = World(s, "gh1609")
    p2 = w.h["p2"][:12]
    w.refused("gh1609", "p2", f"commit {p2} ", "demo 'demo#acceptance-a' changes covers")
    line = w.carried("gh1609", "p")
    ev = f"evidence evidence/{RUN2}.md (run {RUN2})"
    assert f"eval repin {w.h['p'][:12]} moves qc's demos to run {RUN2}, {ev}" in line, line


def lane_merge(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-guard-lane-merge: `merge <L's PR> L2`, the owner's answer at
    J on record: refused naming the worker's commit X; then `merge <L's PR> L`: it goes ahead, its
    proof naming the worker's merge of main W1 and the merges W2 and L."""
    w = World(s, "gh1610")
    h = {k: v[:12] for k, v in w.h.items()}
    w.refused("gh1610", "l2", f"commit {h['x']} 'feat: worker code'")
    line = w.carried("gh1610", "l")
    assert f"clean merge of main {h['w1']}: lane hunks identical" in line, line
    assert f"lane merge {h['w2']}, git's own merge" in line, line
    assert f"lane merge {h['l']}, git's own merge" in line, line


if __name__ == "__main__":
    main(resolution_carry, resolution_refused, resolution_refused_ci, repin, lane_merge)
