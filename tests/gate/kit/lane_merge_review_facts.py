"""The scenario of tests/gate/kit/test_lane_merge_review_facts.py (its item), this file its command
(testkit.main): the merge ask shows the lane's review history beside its verdict
(issue-lifecycle #lanes-review-findings, #acceptance-merge-ask-review-facts; #1592).

The recorded lane of tests/gate/kit/lane_review_resolution.py (its docstring: the scratch lane, PR
946 and the tape of real gh's answers), replayed as its `resolution` scenario runs it up to the
merge ask that passes: the review verdict on J, then one clear `verdict --resolution` on the merge.
Before that pass, the lane gh930's record in the session state names the PR, and its hand-off log
holds three `review` lines, two blocking (comms #handoff-kind-review), a code-reviewer spawn, a
blocking code-review finding and a note, and one `shadow` line for the PR and one for another
(comms #handoff-kind-shadow), as the supervisor and `verdict` write them.
"""

from __future__ import annotations

import json

from lane_review_resolution import PR, ST, Lane, build
from testkit import Scratch, main

HEADING = "Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):"


def log_lines(head: str) -> list[dict[str, object]]:
    """The lane's hand-off log: three review runs, two blocking, a code-reviewer spawn, a blocking
    finding and a note, one would-be note on this PR at HEAD and one on another PR."""
    review = {"kind": "review", "ticket": "gh930"}
    finding = {"kind": "finding", "source": "code-review", "class": "lost-edit"}
    shadow = {"kind": "shadow", "head": head, "where": "app.py", "reason": "state set by hand"}
    return [
        {"at": "2026-11-17T09:00:00Z", "kind": "spawn", "role": "code-reviewer", "name": "cr"},
        {**review, "at": "2026-11-17T09:10:00Z", "verdict": "blocking", "blockers": 1, "round": 1},
        {**finding, "at": "2026-11-17T09:10:01Z", "blocking": True, "summary": "a block"},
        {**finding, "at": "2026-11-17T09:10:01Z", "blocking": False, "summary": "a note"},
        {**shadow, "at": "2026-11-17T09:10:02Z", "pr": PR, "class": "lost-edit"},
        {**shadow, "at": "2026-11-17T09:10:02Z", "pr": PR + 1, "class": "other-pr"},
        {**review, "at": "2026-11-17T09:20:00Z", "verdict": "blocking", "blockers": 1, "round": 2},
        {**review, "at": "2026-11-17T09:30:00Z", "verdict": "clear", "blockers": 0, "round": 3},
    ]


def facts(s: Scratch) -> None:
    """issue-lifecycle#acceptance-merge-ask-review-facts: with no lane record naming the PR, the
    failing ask says the log was not read and counts the PR's resolution reviews, none yet; with
    the lane's record and log, three code reviewer runs, two blocking, one resolution review and
    one would-be note, the ask passes and shows them beside the review verdict, after its rounds."""
    lane = Lane(s)
    build(lane)
    h, clear = lane.h, str(s.root / "clear")
    m12 = h["m"][:12]
    lanes = s.root / "xdg" / "octo-feather" / "lanes"
    lane.setpr(h["h2"], "")
    j_report = s.root / "clear-j"
    j_report.write_text(f"{(s.root / 'clear').read_text()}Range: {h['b']}..{h['j']}\n")
    h["url"] = lane.lane(0, "verdict", str(PR), h["j"], str(j_report)).out
    lane.setpr(h["h2"], lane.body(h["h2"], h["m"]))
    err = lane.lane(1, "merge-ask", str(PR), *ST).err.split("\n")
    i = err.index(HEADING)
    assert err[i + 1 : i + 4] == [
        (
            "- code reviewer runs, blocking runs, would-be notes: not read (no lane record in "
            f"{lanes} names PR #{PR})"
        ),
        "- resolution reviews: 0 (the PR's verdict --resolution comments)",
        "",
    ], err
    rurl = lane.lane(0, "verdict", str(PR), m12, clear, "--resolution").out
    lane.lane(1, "merge-ask", str(PR), *ST)
    reviewed = (
        f"Reviewed: {h['j'][:12]} to {m12}: qc status commits {h['h'][:12]} change only "
        f"{ST[1]}; resolution of merge {m12} (app.py) reviewed clear: {rurl}"
    )
    lane.setpr(h["h2"], lane.body(h["h2"], h["m"], reviewed + "\n"))
    lanes.mkdir(parents=True, exist_ok=True)
    (lanes / "gh930.toml").write_text(f'supervisor = "w9:p1"\nrepository = "o/r"\npr = {PR}\n')
    (lanes / "gh930.handoffs.jsonl").write_text(
        "".join(json.dumps(d) + "\n" for d in log_lines(h["m"]))
    )
    out = lane.lane(0, "merge-ask", str(PR), *ST).out.split("\n")
    i = out.index(HEADING)
    assert out[i + 1 : i + 6] == [
        (
            "- code reviewer runs: 3 (lane gh930's hand-off log, review lines; its code-reviewer "
            "spawn lines: 1)"
        ),
        "- blocking runs: 2 (its blocking code-review finding lines: 1)",
        "- resolution reviews: 1 (the PR's verdict --resolution comments)",
        f"- would-be notes: 1 (the lane's shadow lines for PR #{PR}): lost-edit 1",
        "",
    ], out
    rounds = out.index("Review rounds (from the verdict comment, issue-lifecycle #lanes-one-head):")
    assert rounds < i, "the facts come after the review rounds, beside the verdict"


if __name__ == "__main__":
    main(facts)
