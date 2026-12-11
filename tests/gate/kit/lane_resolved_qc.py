"""The scenarios of tests/gate/kit/test_lane_resolved_qc.py (its items), this file their command
(testkit.main): `octo-feather-lane merge-ask` on a lane that took main after its review verdict
(#1618; the rule: issue-lifecycle #lanes-one-head): the review verdict at R, a merge of main M
after R that resolved a conflict, M's clear resolution verdict, qc run on M and its status-only
commit S the PR head. The check judges M, the head qc judged, on R's verdict with M's resolution
verdict, and carries CI from M to S, naming M; no new review and no new qc run. Offline: the
testkit's gh answers only real gh's recorded answers, unmodified
(testkit/recordings/merge-ask-resolved-qc-1618.json, recorded by testkit/capture.py from
testkit/scenarios/merge-ask-resolved-qc-1618.json).

The seen case: kit PR #1537 (lane gh1519, director log 2026-12-07T05:17:50Z), review verdict and
approval at ffdfb05e, resolved main merge 29f1c304, qc's status commit on top: merge-ask judged
the status-only head (no qc result there, its CI skipped), and each qc rerun only added another
status commit.

Its shape, on 0xTomDaniel/octo-feather-realcase (public, throwaway content): base branch BASE (B:
app.py, notes.txt, the status file STATUS with demo#acceptance-a built by an earlier PR, qc.toml
whose demo covers app.py, and the check workflow, which skips its check job on a push changing
only status files; then B2, main's line 1 of app.py, in conflict with the lane, and notes.txt),
PR #PR on LANE (R, the lane's line 1, so the lane makes acceptance-a stale and builds no
criterion; M, B2 merged into R, the resolution keeping the lane's line; S, qc's status-only
commit judging M, the PR head). R's review verdict and M's `verdict --resolution` were posted on
the PR, the PR body holds the merge ask, CI ran on M (main's notes.txt in its push) and skipped
its check on S; then the PR was closed and both branches deleted. The scratch repo (build)
rebuilds those commits byte for byte (GIT_ENV), the lane's checkout at S, origin's BASE at B2, a
full gate pass recorded at M, qc's report at M passing acceptance-a.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from testkit import Scratch, kit, main

if TYPE_CHECKING:
    from collections.abc import Callable

    from testkit import Ran

L = kit("octo-feather-lane")
TAPE = Path(__file__).parent / "testkit" / "recordings" / "merge-ask-resolved-qc-1618.json"
REPO = "0xTomDaniel/octo-feather-realcase"
BASE, LANE = "gh1535-1618-base", "gh1535-1618-lane"
PR = 87
STATUS = "docs/specs/demo.status.json"
RESOLVED = "Merge main, conflict resolved"
DATE = "2026-12-08T00:00:00Z"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_AUTHOR_DATE": DATE,
    "GIT_COMMITTER_DATE": DATE,
}
# The check job skips a push that changes only status files (the kit's own scope job's rule,
# .github/workflows/check.yml), so S's check is skipped and M's runs.
WORKFLOW = """name: check
on:
  pull_request:
    types: [opened, synchronize, reopened]
jobs:
  scope:
    runs-on: ubuntu-24.04
    outputs:
      code: ${{ steps.diff.outputs.code }}
    steps:
      - if: github.event.action == 'synchronize'
        uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - id: diff
        if: github.event.action == 'synchronize'
        uses: dorny/paths-filter@ceb8a2b8f2d89434be7ff52d3de7ec3738c5cc9d # v4.0.3
        with:
          token: ''
          base: ${{ github.event.before }}
          predicate-quantifier: every
          filters: |
            code:
              - '**'
              - '!docs/specs/*.status.json'
  check:
    needs: scope
    if: needs.scope.outputs.code != 'false'
    runs-on: ubuntu-24.04
    steps:
      - run: echo ok
"""
QC_TOML = 'format = 2\n\n[demo."demo#acceptance-a"]\ncommand = "true"\ncovers = ["app.py"]\n'


def status(evidence: str) -> str:
    """STATUS: demo#acceptance-a built by PR 1, its EVIDENCE line."""
    row = {"status": "built", "pr": 1, "evidence": evidence}
    d = {"spec": "demo.spec.html", "accepted_commit": "0123abc", "criteria": {"acceptance-a": row}}
    return json.dumps(d, indent=1) + "\n"


def app(line1: str) -> str:
    return line1 + "\n" + "".join(f"{i}\n" for i in range(2, 21))


def build(git: Callable[..., str], r: Path) -> dict[str, str]:
    """The case's commits (the docstring) rebuilt in a new repo R by GIT (git ARGS in R, its
    stdout): {name: sha}; BASE at B2, LANE at S, checked out."""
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
    files = {
        "app.py": app("1"),
        "notes.txt": "notes\n",
        STATUS: status("pr 1"),
        "qc.toml": QC_TOML,
        ".github/workflows/check.yml": WORKFLOW,
    }
    commit("b", "base", [], files)
    main = {"notes.txt": "notes\nmain\n"}
    commit("b2", "main: line 1 and notes", [h["b"]], {"app.py": app("main")} | main)
    commit("r", "feat: the lane's line 1", [h["b"]], {"app.py": app("lane")})
    commit("m", RESOLVED, [h["r"], h["b2"]], {"app.py": app("lane")} | main)
    commit("s", f"qc: built acceptance-a (judged {h['m'][:12]})", [h["m"]], {STATUS: status("qc")})
    git("branch", "-f", BASE, h["b2"])
    git("branch", "-f", LANE, h["s"])
    git("checkout", "-q", "-f", LANE)
    return h


class World:
    """S's lane checkout (build) at S, origin's BASE at B2, a full gate pass recorded at M, qc's
    report at M, and gh on the tape."""

    def __init__(self, s: Scratch) -> None:
        self.s, self.r = s, s.root / "repo"
        s.env.pop("HERDR_SESSION", None)
        s.env |= {"XDG_STATE_HOME": str(s.root / "xdg"), "OCTO_FEATHER_QC_DIR": str(s.root / "qc")}
        self.r.mkdir()

        def git(*a: str) -> str:
            return s.run(["git", "-C", str(self.r), *a], env=GIT_ENV).out

        self.h = build(git, self.r)
        s.git(self.r, "update-ref", f"refs/remotes/origin/{BASE}", self.h["b2"])
        s.git(self.r, "checkout", "-q", "--detach", self.h["m"])
        s.run(
            [kit("octo-feather-gate"), "record", "--reason", "lane final head", "--seconds", "1"],
            cwd=self.r,
        )
        s.git(self.r, "checkout", "-q", "-f", LANE)
        m = self.h["m"]
        result = {
            "id": "acceptance-a",
            "verdict": "pass",
            "evidence": "complete",
            "decision": "the demo's checks",
            "record": "rec-a",
            "head": m,
        }
        report = {"head": m, "ids": ["acceptance-a"], "spec": "demo", "results": [result]}
        (s.root / "qc").mkdir()
        (s.root / "qc" / f"{m}-20261208T000000Z-r.json").write_text(json.dumps(report))
        s.gh.store("tape.json", json.loads(TAPE.read_text()))

    def ask(self, want: int) -> Ran:
        """The demo: `octo-feather-lane merge-ask PR --status STATUS --repo REPO`, exit WANT,
        printed."""
        args = ["merge-ask", str(PR), "--status", STATUS, "--repo", REPO]
        r = self.s.run([L, *args], want=want, cwd=self.r)
        sys.stdout.write(f"$ octo-feather-lane {' '.join(args)}  # exit {r.rc}\n{r.out}{r.err}\n")
        return r


def judged_merged(s: Scratch) -> None:
    """issue-lifecycle#acceptance-review-resolution: the merge ask passes on R's review verdict
    with M's resolution verdict, judging M, the head qc judged: its Judged proof M to S, its
    Reviewed proof R to M naming M's resolution verdict."""
    w = World(s)
    h = {k: v[:12] for k, v in w.h.items()}
    out = w.ask(0).out.splitlines()
    judged = f"Judged: {h['m']} to {h['s']}: qc status commits {h['s']} change only {STATUS}"
    assert judged in out, out
    reviewed = [x for x in out if x.startswith(f"Reviewed: {h['r']} to {h['m']}: ")]
    assert reviewed, out
    want = f"resolution of merge {h['m']} (app.py) reviewed clear: https://github.com/{REPO}/pull/"
    assert want in reviewed[0], reviewed


def ci_carried(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-status-only: in that case the check takes CI from M, the
    head qc judged, naming it, for the status-only head S."""
    w = World(s)
    h = {k: v[:12] for k, v in w.h.items()}
    out = w.ask(0).out.splitlines()
    carried = f"- check: skipped on {h['s']}; success on {h['m']}, the judged head"
    assert carried in out, out
    read = f"api repos/{REPO}/commits/{w.h['m']}/check-runs"
    assert any(read in x for x in s.gh.log()), s.gh.log()


if __name__ == "__main__":
    main(judged_merged, ci_carried)
