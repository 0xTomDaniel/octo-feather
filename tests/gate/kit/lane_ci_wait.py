"""The scenarios of tests/gate/kit/test_lane_ci_wait.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane ci-wait, the kit's one wait for CI (#1536; why its
route: scripts/ci_wait.py's docstring), offline: the testkit's gh answers only real gh's recorded
answers (testkit/recordings/lane-ci-wait.json, gh 2.102.0 on 0xTomDaniel/octo-feather,
2026-12-06: each PR's head, and the repo's newest 100 runs, the shared answer). A PR whose newest
run of each workflow on its head concluded success exits 0, listing each; a red one exits 1
naming it. A second wait within the poll interval reads the box's shared answer, never GitHub's
run list again (the tape holds one: a second call would find no recording). A PR whose head
has no run in a full page (its runs older than the newest 100) reads its own commit's list. A
rate-limited run list (real gh's recorded refusal at a spent core limit, then its recorded `gh
api rate_limit`, both testkit/recordings/gh-rate-limited.json, replayed unchanged) is told as
rate_limit reads and waited out.

PR #1817's two runs on one head (#1819, #1844; testkit/recordings/lane-ci-wait-1817.json, gh
2.102.0, 2026-12-22, its own commits' lists past the green tape's full page): marking the draft
ready fired two pull_request runs of check on head 79b0a889, run 50263881034 the real one and run
50263881275, newer, skipped (check.yml's draft guard). ci-wait waits while the real one runs, then
reports it, never the skipped one; the draft's earlier head e9ffac0b, its only run skipped, is no
CI, refused naming that run. Two answers are derived from the recorded ones, each named where it
is made: PR #1817's view, its head now 5ffcfa9c, as gh printed it at each head; and the head's run
list while the real run ran (its status in_progress, no conclusion yet, as gh lists a running run).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Scratch, kit, main

TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-ci-wait.json"
LIMITED = TAPE.with_name("gh-rate-limited.json")
REPO = "0xTomDaniel/octo-feather"
RUNS = f"https://github.com/{REPO}/actions/runs"


def tape(s: Scratch, scenario: str) -> list[dict[str, object]]:
    """SCENARIO's recordings as gh's tape, its PR view twice (GitHub answers a read the same),
    the run list once; the box's shared answer in this scratch's state dir."""
    view, listed = cast("list[dict[str, object]]", json.loads(TAPE.read_text())[scenario])
    s.env.pop("HERDR_SESSION", None)
    s.env.pop("OCTO_FEATHER_CI_INTERVAL", None)  # the default interval: the answer stays fresh
    s.env["XDG_STATE_HOME"] = str(s.root / "xdg")
    s.gh.store("tape.json", [view, listed, view])
    return [view, listed]


def green(s: Scratch) -> None:
    """PR 1512's head, its check run success: exit 0, the run listed; again, from the shared
    answer."""
    tape(s, "green")
    for _ in range(2):
        r = s.run([kit("octo-feather-lane"), "ci-wait", "1512", "--repo", REPO])
        assert r.out == (
            f"CI on PR #1512's head d092e920457d:\n- check success {RUNS}/47668482111"
        ), r.out
    lists = [x for x in s.gh.log() if x.startswith("run list")]
    fields = "databaseId,status,conclusion,workflowName,url,headSha,event"
    want = [f"run list --limit 100 --json {fields} -R {REPO}"]
    assert lists == want, f"not one shared run list for two waits: {s.gh.log()}"


def red(s: Scratch) -> None:
    """PR 1537's head: its draft run skipped, then its newest check run failed: exit 1 naming it."""
    tape(s, "red")
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1537", "--repo", REPO], want=1)
    want = f"CI on PR #1537's head 15f27af600a1:\n- check failure {RUNS}/47677801794"
    assert r.out == want, r.out
    assert "CI red on 15f27af600a1: check failure" in r.err, r.err


def fallback(s: Scratch) -> None:
    """PR 1301's head, its run older than the green tape's full page of 100: that commit's own
    run list read, its check run success, exit 0."""
    _, listed = tape(s, "green")
    view, own = cast("list[dict[str, object]]", json.loads(TAPE.read_text())["fallback"])
    s.gh.store("tape.json", [view, listed, own])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1301", "--repo", REPO])
    assert r.out == (f"CI on PR #1301's head 0e980eea6eba:\n- check success {RUNS}/45757695848"), (
        r.out
    )
    lists = [x for x in s.gh.log() if x.startswith("run list")]
    assert len(lists) == 2, f"not the shared page, then the commit's own list: {lists}"
    assert lists[1].startswith("run list --commit 0e980eea6ebab2ef7eae83c93c98475cf7d3a0dd"), lists


def rate_limited(s: Scratch) -> None:
    """The green tape, its first run list answered with gh's recorded refusal at a spent core
    limit (recorded for a `gh run view`; its bytes unchanged, replayed for the run list), then
    `gh api rate_limit` as recorded: no hourly limit at 0 there, so told as a secondary limit and
    waited out (interval 0 here), the wait going on to the green run."""
    view, listed = tape(s, "green")
    rec = json.loads(LIMITED.read_text())
    refused = cast("dict[str, object]", rec["run_refused"][0]) | {"request": listed["request"]}
    s.gh.store("tape.json", [view, refused, listed, *rec["rate_limit"]])
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1512", "--repo", REPO])
    told = "gh rate-limited: no hourly limit at 0 (gh api rate_limit): a secondary limit"
    assert told in r.err, r.err
    assert r.out.endswith(f"- check success {RUNS}/47668482111"), r.out
    assert "api rate_limit" in s.gh.log(), s.gh.log()


PR1817 = TAPE.with_name("lane-ci-wait-1817.json")


Rec = dict[str, object]


def pr_1817(s: Scratch, head: str) -> tuple[Rec, Rec, Rec]:
    """PR #1817's recorded view, its headRefOid HEAD (derived: the head it had then), the green
    tape's full page (the shared answer, read every poll: interval 0), HEAD's recorded run list."""
    _, page = tape(s, "green")
    view, *lists = cast("list[Rec]", json.loads(PR1817.read_text()))
    out = cast("str", view["out"]).replace("5ffcfa9c2540e1cc4e5c690d80eedde2fa878be0", head)
    own = next(x for x in lists if head in cast("str", x["request"]))
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"
    return view | {"out": out}, page, own


def two_runs(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-alongside: PR #1817's head 79b0a889, its real run
    50263881034 in progress beside its newer skipped run 50263881275: ci-wait waits, then reports
    the real run's success, never the skipped one."""
    head = "79b0a8897158cfe6456ad6e05d30cc761aabab5f"
    view, page, done = pr_1817(s, head)
    rs = json.loads(cast("str", done["out"]))
    real = next(r for r in rs if r["databaseId"] == 50263881034)
    real |= {"status": "in_progress", "conclusion": ""}  # derived: while it ran (09:12 to 09:36)
    running = done | {"out": json.dumps(rs) + "\n"}
    s.gh.store("tape.json", [view, page, page, page, running, running, done])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1817", "--repo", REPO])
    assert r.out == f"CI on PR #1817's head 79b0a8897158:\n- check success {RUNS}/50263881034", (
        r.out
    )
    own = [x for x in s.gh.log() if x.startswith(f"run list --commit {head}")]
    assert len(own) == 3, f"not waited while run 50263881034 ran: {s.gh.log()}"


def only_skipped(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-alongside: PR #1817's draft head e9ffac0b, its only run
    50248757872 skipped: no CI, refused naming that run (--wait 0: no run comes)."""
    view, page, own = pr_1817(s, "e9ffac0b1364153bc37a59a7f46ca9c226fa6fc0")
    s.gh.store("tape.json", [view, page, own])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1817", "--wait", "0", "--repo", REPO], want=1)
    assert r.out == "", r.out
    want = (
        "no CI on PR #1817's head e9ffac0b1364 within 0s: its only runs skipped "
        f"(check skipped {RUNS}/50248757872)"
    )
    assert want in r.err, r.err


if __name__ == "__main__":
    main(green, red, fallback, rate_limited, two_runs, only_skipped)
