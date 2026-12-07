"""The scenarios of tests/gate/kit/test_lane_ci_wait.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane ci-wait, the kit's one wait for CI (#1536; why its
route: scripts/ci_wait.py's docstring), offline: the testkit's gh answers only real gh's recorded
answers (testkit/recordings/lane-ci-wait.json, gh 2.102.0 on 0xTomDaniel/octo-feather,
2026-12-06: each PR's head, and the repo's newest 100 runs, the shared answer). A PR whose newest
run of each workflow on its head concluded success exits 0, listing each; a red one exits 1
naming it. A second wait within the poll interval reads the box's shared answer, never GitHub's
run list again (the tape holds one: a second call would find no recording). A run list with a
field of the wrong type is refused naming that run and field. A PR whose head has no run in a
full page (its runs older than the newest 100) reads its own commit's list. A rate-limited run
list is told with the reset `gh api rate_limit` names (its recording, core spent to 0 with a
reset already past) and waited out; a rate_limit answer with a field of the wrong type is refused
naming that field.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Ran, Scratch, kit, main

TAPE = Path(__file__).parent / "testkit" / "recordings" / "lane-ci-wait.json"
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


def malformed(s: Scratch) -> None:
    """The green tape's run list, its newest run's conclusion null (no gh prints): exit 1 naming
    the run and the field, no CI line."""
    view, listed = tape(s, "green")
    rows = cast("list[dict[str, object]]", json.loads(str(listed["out"])))
    rows[0]["conclusion"] = None
    s.gh.store("tape.json", [view, listed | {"out": json.dumps(rows)}])
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1512", "--repo", REPO], want=1)
    assert r.out == "", r.out
    want = f"gh run list printed run {rows[0]['databaseId']}'s conclusion None, want a string"
    assert want in r.err, r.err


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


def limited(s: Scratch, reset: object) -> Ran:
    """The green tape, its first run list refused at the limit (real gh's refusal, recorded), then
    `gh api rate_limit` as recorded, core spent: 0 of 5000 left until RESET."""
    view, listed = tape(s, "green")
    rl = cast("list[dict[str, object]]", json.loads(TAPE.read_text())["rate_limit"])[0]
    d = cast("dict[str, dict[str, dict[str, object]]]", json.loads(str(rl["out"])))
    d["resources"]["core"] |= {"used": 5000, "remaining": 0, "reset": reset}
    refused = cast("list[dict[str, object]]", json.loads(TAPE.read_text())["refused"])[0]
    s.gh.store("tape.json", [view, refused, listed, rl | {"out": json.dumps(d)}])
    want = 0 if isinstance(reset, int) else 1
    return s.run([kit("octo-feather-lane"), "ci-wait", "1512", "--repo", REPO], want=want)


def rate_limited(s: Scratch) -> None:
    """Core spent until 17:11:04Z (#1533's hour, already past): told with that reset, waited out,
    the wait going on to the green run."""
    r = limited(s, 1796577064)
    told = "gh rate-limited: core 0 of 5000 left until 2026-12-06T17:11:04Z (gh api rate_limit)"
    assert told in r.err, r.err
    assert r.out.endswith(f"- check success {RUNS}/47668482111"), r.out


def limit_malformed(s: Scratch) -> None:
    """core.reset no epoch: refused naming resources.core.reset, no CI line."""
    r = limited(s, "not-an-epoch")
    assert r.out == "", r.out
    want = "gh api rate_limit printed resources.core.reset 'not-an-epoch', want a whole number"
    assert want in r.err, r.err


if __name__ == "__main__":
    main(green, red, malformed, fallback, rate_limited, limit_malformed)
