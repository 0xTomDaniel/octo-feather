"""The scenarios of tests/gate/kit/test_lane_done.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane done, the supervisor's lane close (spec issue-lifecycle
#gates-pr-line, #acceptance-merge-linear, #acceptance-merge-approved-head,
#acceptance-no-github-issue), offline. A Linear target's close, against the testkit's Linear
stand-in (testkit/linear.py replaying tests/fixtures/linear-lane-done/*/tape.json) with the
testkit's gh first on PATH, moves the parent and every ticket (each shipped) to done through the
tracker skill's issue-done, leaves a Canceled ticket Canceled, and runs no gh at all (no GitHub
issue filed or closed); a GitHub target's close, the testkit's gh answering only real gh's recorded
answers (testkit/recordings/lane-done.json), closes every sub-issue the lane shipped and then the
parent through issue-done, and files nothing. A sub-issue the lane shipped is one whose worker
branch (<lane key>-<its key>) the lane branch integrated, read from the merges of the lane
worktree's head; every other one is left as it is and named (split: lane gh1528's PR #1550, #1564).
A ticket the tracker cannot move fails naming it, after the others were tried, the parent last."""

from __future__ import annotations

import json
import os
from pathlib import Path

from testkit import FIXTURES, HERE, Ran, Scratch, kit, main

TAPES = FIXTURES / "linear-lane-done"
# gh 2.102.0 on 0xTomDaniel/octo-feather, 2026-11-17 (each recording's source): one real
# `octo-feather-lane done 944` on scratch issues, open parent #944 with open sub-issue #945 and
# already-closed #938, which closed #945 and #944.
TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-done.json"
# gh 2.102.0 on 0xTomDaniel/octo-feather, 2026-12-09: one real `octo-feather-lane done 1528 --head
# 3e5bba78^2` (PR #1550's head) after the fix, every ticket already closed by the bug (#1564).
SPLIT = TAPE.with_name("lane-done-split.json")


def done(s: Scratch, repo: str, *args: str, want: int = 0) -> Ran:
    return s.run([kit("octo-feather-lane"), "done", *args], want=want, cwd=s.root / repo)


def lane(s: Scratch, repo: str, key: str, *workers: str) -> None:
    """REPO, a new git repo on lane branch KEY cut from main, each of WORKERS (worker branches,
    each first taking a merge of main, as a worker does) merged into it as `just integrate` merges:
    `git merge --no-ff --no-edit`."""
    r = s.root / repo
    s.git(s.root, "init", "-q", "-b", "main", repo)
    s.git(r, "commit", "-q", "--allow-empty", "-m", "base")
    s.git(r, "branch", key)
    for w in workers:
        s.git(r, "switch", "-q", "-c", w, key)
        s.git(r, "commit", "-q", "--allow-empty", "-m", w)
        s.git(r, "switch", "-q", "main")
        s.git(r, "commit", "-q", "--allow-empty", "-m", f"main moves under {w}")
        s.git(r, "switch", "-q", w)
        s.git(r, "merge", "-q", "--no-ff", "--no-edit", "main")
        s.git(r, "switch", "-q", key)
        s.git(r, "merge", "-q", "--no-ff", "--no-edit", w)


def linear(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-linear, #acceptance-no-github-issue: a Linear target's
    close moves ENG-123 and its tickets to Done (ENG-125 stays Canceled, another lane's ENG-200
    untouched), no gh run; a rerun leaves done tickets as they are; an unknown parent is named; a
    team with no completed state: every move fails, each named, the parent tried last; no parent
    is a usage error."""
    fl, fl2 = s.root / "fl", s.root / "fl2"
    for d, tape in ((fl, "close"), (fl2, "no-done-state")):
        d.mkdir()
        (d / "tape.json").symlink_to(TAPES / tape / "tape.json")
    s.env |= {
        "FAKE_LINEAR": str(fl),
        "PATH": f"{s.bin}{os.pathsep}{HERE / 'linear'}{os.pathsep}{s.env['PATH']}",
    }
    lane(s, "lin", "eng-123", "eng-123-eng-124", "eng-123-eng-125", "eng-123-eng-126")
    (s.root / "lin" / ".octo-feather.toml").write_text('tracker = "linear"\n')

    def logged() -> list[list[list[str]]]:
        return [
            json.loads(x) for x in (Path(s.env["FAKE_LINEAR"]) / "log").read_text().splitlines()
        ]

    def moved() -> list[str]:
        """Each move the stand-in logged: KEY STATE."""
        return [f"{a[2]} {a[4]}" for a, _ in logged() if a[:2] == ["issue", "update"]]

    r = done(s, "lin", "eng-123")
    want = "ENG-124: done\nENG-125: done\nENG-126: done\nENG-123: done\n"
    assert r.out == want + "ENG-123: parent and 3 tickets done", f"linear done output: {r.out}"
    both = ["ENG-124 completed", "ENG-123 completed"]
    left = "canceled ENG-125 and done ENG-126 left"
    assert moved() == both, f"want ENG-124 then ENG-123 moved to Done, {left}: {moved()}"
    other = [c for c in logged() if "ENG-200" in json.dumps(c)]
    assert not other, f"another lane's ENG-200 touched: {other}"
    assert not s.gh.log(), (
        f"a Linear lane's close ran gh (no GitHub issue may be filed or closed): {s.gh.log()}"
    )
    done(s, "lin", "ENG-123")  # a rerun leaves done tickets as they are
    assert moved() == both, f"rerun moved again: {moved()}"
    r = done(s, "lin", "ENG-999", want=1)
    assert "tracker script linear/issue-view ENG-999 failed" in r.err, f"unknown parent: {r.err}"
    s.env["FAKE_LINEAR"] = str(fl2)
    r = done(s, "lin", "ENG-123", want=1)
    failed = (
        r.out == "ENG-125: done"
        and "ENG-123: 3 of 4 not done" in r.err
        and any(
            x.startswith("  - ENG-124: ") and "Workflow state not found" in x
            for x in r.err.split("\n")
        )
        and "  - ENG-123: " in r.err
        and "rerun `octo-feather-lane done ENG-123`" in r.err
    )
    assert failed, f"failed moves: {r.out} {r.err}"
    tried = ["ENG-124 completed", "ENG-126 completed", "ENG-123 completed"]
    assert moved() == tried, f"moves tried: want both tickets, then the parent: {moved()}"
    r = done(s, "lin", want=1)
    assert "usage: octo-feather-lane done PARENT" in r.err, f"usage: {r.err}"


def github(s: Scratch) -> None:
    """A GitHub target (no .octo-feather.toml): open parent 944 with open sub-issue 945 and
    already-closed 938: 938, 945, then 944 closed through issue-done; gh asked only issue view and
    issue close. An unrecorded parent: testkit/gh.py's replay owns the refusal."""
    lane(s, "gh", "gh944", "gh944-938", "gh944-945")
    s.gh.store("tape.json", json.loads(TAPE.read_text()))
    r = done(s, "gh", "944")
    want = "938: done\n945: done\n944: done\n944: parent and 2 tickets done"
    assert r.out == want, f"github done output: {r.out}"
    log = s.gh.log()
    closes = [x for x in log if x.startswith("issue close")]
    assert closes == ["issue close 938", "issue close 945", "issue close 944"], (
        f"github closes: {log}"
    )
    assert all(x.startswith(("issue view ", "issue close ")) for x in log), (
        f"github close ran another gh command: {log}"
    )
    r = done(s, "gh", "9", want=1)
    unrecorded = "fake gh: no recording for call 1 of 'issue view 9 --json "
    assert "tracker script github-issues/issue-view 9 failed" in r.err, f"unrecorded: {r.err}"
    assert unrecorded in r.err, f"unrecorded: {r.err}"


def split(s: Scratch) -> None:
    """issue-lifecycle#gates-pr-line on lane gh1528's split (#1564), the testkit's gh answering only
    real gh's recorded answers of one real `done 1528 --head` PR #1550's head
    (testkit/recordings/lane-done-split.json): parent 1528 with sub-issues 1529-1532, 1536, 1548
    and 1549; its lane integrated only gh1528-1536 (the director split the rest to a follow-up
    lane), as PR #1550's merges did. `done 1528` from the lane worktree closes 1536, then 1528,
    each read back, and names the other six left as they are: no gh call touches them."""
    s.gh.store("tape.json", json.loads(SPLIT.read_text()))
    lane(s, "gh", "gh1528", "gh1528-1536")
    r = done(s, "gh", "1528")
    left = "6 not shipped (no worker branch of it integrated), left as they are"
    want = f"1536: done\n1528: done\n1528: parent and 1 tickets done; {left}: " + ", ".join(
        str(k) for k in (1529, 1530, 1531, 1532, 1548, 1549)
    )
    assert r.out == want, f"split done output: {r.out}"
    view = "--json number,title,body,state,url,parent,subIssues,blockedBy"
    calls = [f"issue view 1528 {view}", "issue close 1536", f"issue view 1536 {view}"]
    calls += ["issue close 1528", f"issue view 1528 {view}"]
    assert s.gh.log() == calls, f"split gh calls: {s.gh.log()}"


if __name__ == "__main__":
    main(linear, github, split)
