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

A skipped run never stands for a head's CI (#1844; the fault's origin: PR #1817, #1819). PR
#1847's draft head 59bfd8c4, its only run 50993341192 skipped (check.yml's draft guard), is no
CI, refused naming that run (testkit/recordings/lane-ci-wait-1847-skipped.json, gh 2.102.0,
2026-12-22, unmodified). Its next head 46bad0d1, as GitHub listed it in time (each answer
unmodified, gh 2.102.0, 2026-12-22): pushed while a draft and marked ready, its synchronize run
50996176956 still running, later skipped (lane-ci-wait-1847-pushed.json, 07:03:09Z; the ready
event's run went to the old head); reopened, real run 50996596966 running beside that skipped one
(lane-ci-wait-1847-running.json, 07:05:53Z); the real run completed success
(lane-ci-wait-1847-done.json, 07:28:46Z). ci-wait waits through both, then reports the real run.
#1817's order, the skipped run newer than the real one: PR #1847's head d34477e3, pushed to the
ready PR (synchronize: real run 51007662839), then made a draft, closed and reopened (the
reopened event's run 51007718516, newer, skipped by the draft guard); recorded while the real
run ran (lane-ci-wait-1847-newer-running.json, 08:11:26Z) and once it completed success
(lane-ci-wait-1847-newer-done.json, 08:35:55Z), each unmodified. ci-wait waits, then reports the
older real run, never the newer skipped one.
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


SKIPPED = TAPE.with_name("lane-ci-wait-1847-skipped.json")


def only_skipped(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-alongside: PR #1847's draft head 59bfd8c4, its only run
    50993341192 skipped: no CI, refused naming that run (--wait 0: no run comes)."""
    tape(s, "green")
    s.gh.store("tape.json", json.loads(SKIPPED.read_text()))
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1847", "--wait", "0", "--repo", REPO], want=1)
    assert r.out == "", r.out
    want = (
        "no CI on PR #1847's head 59bfd8c42800 within 0s: its only runs skipped "
        f"(check skipped {RUNS}/50993341192)"
    )
    assert want in r.err, r.err


def two_runs(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-alongside: PR #1847's head 46bad0d1 over three polls (the
    recorded pushed, running and done answers, in order, interval 0): ci-wait waits while a run
    runs, then reports real run 50996596966's success, never skipped run 50996176956."""
    tape(s, "green")
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"
    states = ("pushed", "running", "done")
    rec = [json.loads(TAPE.with_name(f"lane-ci-wait-1847-{x}.json").read_text()) for x in states]
    s.gh.store("tape.json", [r for x in rec for r in x])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1847", "--repo", REPO])
    assert r.out == f"CI on PR #1847's head 46bad0d13f62:\n- check success {RUNS}/50996596966", (
        r.out
    )
    lists = [x for x in s.gh.log() if x.startswith("run list")]
    assert len(lists) == 3, f"not waited through the running answers: {s.gh.log()}"


def newer_skipped(s: Scratch) -> None:
    """issue-lifecycle#acceptance-ci-alongside: PR #1847's head d34477e3, its skipped run
    51007718516 newer than its real run 51007662839 (#1817's order), over two recorded polls
    (running, then done; interval 0): ci-wait waits while the real run runs, then reports its
    success, never the newer skipped run."""
    tape(s, "green")
    s.env["OCTO_FEATHER_CI_INTERVAL"] = "0"
    states = ("newer-running", "newer-done")
    rec = [json.loads(TAPE.with_name(f"lane-ci-wait-1847-{x}.json").read_text()) for x in states]
    s.gh.store("tape.json", [r for x in rec for r in x])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1847", "--repo", REPO])
    assert r.out == f"CI on PR #1847's head d34477e34589:\n- check success {RUNS}/51007662839", (
        r.out
    )
    lists = [x for x in s.gh.log() if x.startswith("run list")]
    assert len(lists) == 2, f"not waited while run 51007662839 ran: {s.gh.log()}"


if __name__ == "__main__":
    main(green, red, fallback, rate_limited, only_skipped, two_runs, newer_skipped)
