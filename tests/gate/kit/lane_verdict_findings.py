"""The scenarios of tests/gate/kit/test_lane_verdict_findings.py (its items), this file their
command (testkit.main): a code review's blocking findings carry labelled `Finding:` lines that
`octo-feather-lane verdict` checks in form and labels in shadow (issue-lifecycle
#lanes-review-findings, #acceptance-finding-fields, #acceptance-finding-kind-form,
#acceptance-finding-shadow; #1588).

The recorded case is lane_verdict_rounds.py's (its docstring): PR #1216 in the fake gh at head
ffba6ee7, offline, and round 2's recorded report (tests/fixtures/verdict-rounds/round2.md,
`Verdict: blocking`, one block of class unexercised-smoke), each scenario adding the lines its
reviewer would write: `Range: 6eaf8c7b..ffba6ee7` and the `Finding:` lines it names. The
robustness block is lane gh1459's partial-promotion block of report 168605ef as
evidence/gh1586-replay/gh1459.labels.json labels it (a smudge filter and a kill set by hand). The
lane log is the one `octo-feather-handoff spawn --caller` finds: the scratch state's
lanes/gh1121.toml names the caller's HERDR_PANE_ID its supervisor.
"""

from __future__ import annotations

import json

from lane_verdict_rounds import R2, ROUND2_FINDING, Lane
from testkit import Scratch, fixture, main

RANGE = "6eaf8c7b..ffba6ee7"
RULE = ROUND2_FINDING.strip()
PLANTED = "planted: a slow smudge filter on z.txt and a SIGKILL of the promote process group"
ROBUST = (
    "Finding: block | class: partial-promotion | kind: robustness | at: octo-feather-lane promote"
    f" | from: a clean lane whose promotion is killed inside the final checkout | {PLANTED}"
    " | fix: recover"
)
PANE = "w9:p1"


def post(ln: Lane, findings: str, want: int = 0, name: str = "r") -> str:
    """Round 2's recorded report with FINDINGS (lines) and its Range, posted at ffba6ee7: stderr."""
    p = ln.s.root / f"{name}.md"
    p.write_text(fixture("verdict-rounds/round2.md") + findings + f"Range: {RANGE}\n")
    return ln.lane("verdict", "1216", R2[:12], str(p), want=want).err


def refused(ln: Lane, cases: list[tuple[str, str]]) -> None:
    """Each (findings, want) is refused, its stderr holding WANT, nothing written."""
    for n, (findings, want) in enumerate(cases):
        err = post(ln, findings, want=1, name=f"refused{n}")
        assert want in err, f"{findings!r}: want {want!r}: {err}"
    assert ln.s.gh.writes() == 0, "a refused verdict wrote"


def finding_fields(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-fields: verdict refuses round 2's blocking report with no
    `Finding: block` line (as recorded, or with its line only quoted or fenced: outside the reader
    scope), and a Finding line missing a field its kind needs, naming the finding and the field;
    nothing written."""
    ln = Lane(s)
    ln.pr(R2)
    none = "report says `Verdict: blocking` with no `Finding: block` line"
    refused(
        ln,
        [
            ("", none),
            (f"> {RULE}\n", none),
            (f"```\n{RULE}\n```\n", none),
            ("Finding: note | class: x | kind: rule | at: a.py:1 | breaks: ADR 1\n", none),
            (
                RULE.replace(" | breaks: quality#quality-prompt-smoke", "") + "\n",
                (
                    "finding 1 (class unexercised-smoke) `Finding: block | class: "
                    "unexercised-smoke | kind: rule | at: "
                    "evidence/2026-11-21-gh1215-test-seam-trailers.md:9` has no `breaks:`, which a "
                    "rule finding needs"
                ),
            ),
            (
                f"{RULE}\n" + ROBUST.replace(" | fix: recover", "") + "\n",
                (
                    "finding 2 (class partial-promotion) `Finding: block | class: "
                    "partial-promotion | kind: robustness | at: octo-feather-lane promote | "
                    "from: a clean lane whose promotion is killed inside the final checkout | "
                    "planted: a slow smudge filter on z.txt and a SIGKILL of the promote process "
                    "group` has no `fix:`, which a robustness finding needs"
                ),
            ),
            (
                ROBUST.replace(PLANTED, "planted: none") + "\n",
                "has no `flow:`, which a robustness finding needs when planted is none",
            ),
            (
                RULE.replace(" | at: evidence/2026-11-21-gh1215-test-seam-trailers.md:9", "")
                + "\n",
                (
                    "finding 1 (class unexercised-smoke) `Finding: block | class: "
                    "unexercised-smoke | kind: rule | breaks: quality#quality-prompt-smoke` has no "
                    "`at:`"
                ),
            ),
        ],
    )


def finding_kind_form(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-kind-form: a rule, criterion or test block carrying
    from, planted, flow, fix or seen is refused, saying a block with a reproduction is robustness
    whatever it cites; a test block names its test; nothing written."""
    ln = Lane(s)
    ln.pr(R2)
    robust = "a block with a reproduction is robustness whatever it cites"
    refused(
        ln,
        [
            (f"{RULE} | from: a lane killed mid-checkout | planted: a smudge filter\n", robust),
            (
                (
                    "Finding: block | class: c | kind: criterion | at: scripts/x:3 | breaks: "
                    "issue-lifecycle#acceptance-x | seen: https://github.com/o/r/issues/1\n"
                ),
                robust,
            ),
            (
                (
                    "Finding: block | class: t | kind: test | at: tests/x.py | test: tests/x.py::t"
                    " | fix: refuse\n"
                ),
                robust,
            ),
            (f"{RULE} | flow: octo-feather-lane promote p\n", robust),
            (
                "Finding: block | class: t | kind: test | at: tests/x.py\n",
                (
                    "finding 1 (class t) `Finding: block | class: t | kind: test | at: tests/x.py` "
                    "has no `test:`, which a test finding needs"
                ),
            ),
        ],
    )


def finding_shadow(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-shadow: round 2's report with one rule block and one
    robustness block whose start the reviewer set by hand posts `Verdict: blocking` unchanged; the
    comment labels the robustness block a would-be note with its reason and counts 1 of 2; one
    shadow line lands in the lane log of the caller's pane. With no lane record naming the pane
    the same post writes no log line and says so."""
    ln = Lane(s)
    ln.pr(R2)
    state = s.root / "xdg" / "octo-feather" / "lanes"
    state.mkdir(parents=True)
    (state / "gh1121.toml").write_text(f'supervisor = "{PANE}"\n')
    s.env["HERDR_PANE_ID"] = "w9:p2"  # a pane supervising no lane
    err = post(ln, f"{RULE}\n{ROBUST}\n")
    assert "shadow line(s) not logged: this pane (w9:p2) supervises no lane record" in err, err
    assert not (state / "gh1121.handoffs.jsonl").exists(), "a pane with no lane wrote a lane log"
    s.env["HERDR_PANE_ID"] = PANE
    post(ln, f"{ROBUST}\n{RULE}\n")  # the same blocks, another order: an updated comment
    reason = (
        "state set by hand: a slow smudge filter on z.txt and a SIGKILL of the promote process "
        "group; no public command produces its starting state"
    )
    b = ln.body()
    head = b.split("\n### Rounds\n", 1)[0]
    assert "\nVerdict: blocking\n" in head, b
    assert head.endswith(
        f"\nWould be note: partial-promotion ({reason})\nShadow: 1 of 2 blocks would be notes\n"
    ), head
    lines = [json.loads(x) for x in (state / "gh1121.handoffs.jsonl").read_text().splitlines()]
    assert len(lines) == 1, lines
    assert {k: v for k, v in lines[0].items() if k != "at"} == {
        "kind": "shadow",
        "pr": 1216,
        "head": R2,
        "class": "partial-promotion",
        "where": "octo-feather-lane promote",
        "reason": reason,
    }, lines


if __name__ == "__main__":
    main(finding_fields, finding_kind_form, finding_shadow)
