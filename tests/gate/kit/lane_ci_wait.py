"""The scenarios of tests/gate/kit/test_lane_ci_wait.py (its items), this file their command
(testkit.main): scripts/octo-feather-lane ci-wait, the kit's one wait for CI (#1536; why its
route: scripts/ci_wait.py's docstring), offline: the testkit's gh answers only real gh's recorded
answers (testkit/recordings/lane-ci-wait.json, gh 2.102.0 on 0xTomDaniel/octo-feather,
2026-12-06: each PR's head, and the repo's newest 100 runs, the shared answer). A PR whose newest
run of each workflow on its head concluded success exits 0, listing each; a red one exits 1
naming it. A second wait within the poll interval reads the box's shared answer, never GitHub's
run list again (the tape holds one: a second call would find no recording).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from testkit import Scratch, kit, main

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
    shared = s.root / "xdg" / "octo-feather" / "ci-wait" / "0xTomDaniel__octo-feather.json"
    assert len(json.loads(shared.read_text())["runs"]) == 100, "no shared answer of 100 runs"


def red(s: Scratch) -> None:
    """PR 1537's head: its draft run skipped, then its newest check run failed: exit 1 naming it."""
    tape(s, "red")
    r = s.run([kit("octo-feather-lane"), "ci-wait", "1537", "--repo", REPO], want=1)
    want = f"CI on PR #1537's head 15f27af600a1:\n- check failure {RUNS}/47677801794"
    assert r.out == want, r.out
    assert "CI red on 15f27af600a1: check failure" in r.err, r.err


if __name__ == "__main__":
    main(green, red)
