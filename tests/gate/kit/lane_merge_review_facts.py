"""The scenarios of tests/gate/kit/test_lane_merge_review_facts.py (its items), this file their
command (testkit.main): the merge ask shows the lane's review history beside its verdict
(issue-lifecycle #lanes-review-findings, #acceptance-merge-ask-review-facts; #1592).

The recorded PR #1216 of tests/gate/kit/lane_verdict_rounds.py (its docstring: the scratch repo,
the fake gh, the recorded reports), its rounds posted by `octo-feather-lane verdict`, round 2
blocking then round 3 clear. The lane gh1121's record in the session state names the PR; its
hand-off log holds three `review` lines, two blocking (comms #handoff-kind-review), and one
`shadow` line for the PR (comms #handoff-kind-shadow), as the supervisor and `verdict` write
them; the PR holds one `verdict --resolution` comment beside the verdict comment.
"""

from __future__ import annotations

import json
from typing import cast

from lane_verdict_rounds import PR, R2, R3, Lane
from testkit import Scratch, main

HEADING = "Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):"
MERGE = "0" * 39 + "1"  # a merge of main whose resolution was reviewed; the count reads no git


def log_lines() -> list[dict[str, object]]:
    """The lane's hand-off log: three review runs, two blocking, one would-be note on this PR and
    one on another PR (not this one's), with a code-reviewer spawn, round 2's blocking finding and
    a note between."""
    review = {"kind": "review", "ticket": "gh1215", "round": 1}
    return [
        {
            **review,
            "at": "2026-11-21T09:00:00Z",
            "commit": R2[:12],
            "verdict": "blocking",
            "blockers": 1,
        },
        {
            "at": "2026-11-21T09:30:00Z",
            "kind": "spawn",
            "role": "code-reviewer",
            "name": "code-reviewer-gh1121",
        },
        {
            "at": "2026-11-21T10:00:00Z",
            "kind": "finding",
            "source": "code-review",
            "class": "unexercised-smoke",
            "blocking": True,
            "summary": "round 2's block",
        },
        {
            "at": "2026-11-21T10:00:00Z",
            "kind": "finding",
            "source": "code-review",
            "class": "a-note",
            "blocking": False,
            "summary": "round 2's note",
        },
        {
            **review,
            "at": "2026-11-21T10:00:00Z",
            "commit": R2[:12],
            "verdict": "blocking",
            "blockers": 2,
            "round": 2,
        },
        {
            **review,
            "at": "2026-11-21T11:00:00Z",
            "commit": R3[:12],
            "verdict": "clear",
            "blockers": 0,
            "round": 3,
        },
        {
            "at": "2026-11-21T10:00:01Z",
            "kind": "shadow",
            "pr": PR,
            "head": R2,
            "class": "partial-promotion",
            "where": "octo-feather-lane promote",
            "reason": "state set by hand: a kill",
        },
        {
            "at": "2026-11-21T10:00:01Z",
            "kind": "shadow",
            "pr": PR + 1,
            "head": R2,
            "class": "other-pr",
            "where": "x",
            "reason": "state set by hand: y",
        },
    ]


def facts(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-ask-review-facts: three code reviewer runs, two blocking,
    one resolution review and one would-be note; the merge ask passes and shows them beside the
    review verdict, after the review rounds."""
    ln = Lane(s)
    lanes = s.root / "xdg" / "octo-feather" / "lanes"
    lanes.mkdir(parents=True, exist_ok=True)
    (lanes / "gh1121.toml").write_text(
        f'supervisor = "w1:p2"\nrepository = "o/r"\nissue = "gh1121"\npr = {PR}\n'
    )
    (lanes / "gh1121.handoffs.jsonl").write_text("".join(json.dumps(d) + "\n" for d in log_lines()))
    ln.pr()
    ln.verdict(R2, "round2", "6eaf8c7b..ffba6ee7")
    url = ln.verdict(R3, "round3", "ffba6ee7..2dc6f718").out
    posted = cast("list[dict[str, str]]", s.gh.pr(PR)["comments"])
    resolution = {
        "url": f"https://github.com/o/r/pull/{PR}#issuecomment-9",
        "body": f"<!-- octo-feather-review-resolution: {MERGE} -->\n## Code review: resolution\n\n"
        f"Head: {MERGE}\nVerdict: clear\nChecks: none\n",
    }
    comments = [*posted, resolution]
    ln.pr(R3, comments, url)
    out = ln.ask().out.split("\n")
    i = out.index(HEADING)
    assert out[i + 1 : i + 6] == [
        (
            "- code reviewer runs: 3 (lane gh1121's hand-off log, review lines; its code-reviewer "
            "spawn lines: 1)"
        ),
        "- blocking runs: 2 (its blocking code-review finding lines: 1)",
        "- resolution reviews: 1 (the PR's verdict --resolution comments)",
        "- would-be notes: 1 (the lane's shadow lines for PR #1216): partial-promotion 1",
        "",
    ], out
    rounds = out.index("Review rounds (from the verdict comment, issue-lifecycle #lanes-one-head):")
    assert rounds < i, "the facts come after the review rounds, beside the verdict"


def no_lane(s: Scratch) -> None:
    """No lane record names the PR: the merge ask still passes, saying the log was not read and
    counting the resolution reviews from the PR alone."""
    ln = Lane(s)
    ln.pr()
    ln.verdict(R2, "round2", "6eaf8c7b..ffba6ee7")
    url = ln.verdict(R3, "round3", "ffba6ee7..2dc6f718").out
    ln.keep_body(url)
    out = ln.ask().out.split("\n")
    i = out.index(HEADING)
    assert out[i + 1 : i + 4] == [
        (
            "- code reviewer runs, blocking runs, would-be notes: not read (no lane record in "
            f"{s.root / 'xdg' / 'octo-feather' / 'lanes'} names PR #{PR})"
        ),
        "- resolution reviews: 0 (the PR's verdict --resolution comments)",
        "",
    ], out


if __name__ == "__main__":
    main(facts, no_lane)
