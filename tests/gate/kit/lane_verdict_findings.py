"""The scenarios of tests/gate/kit/test_lane_verdict_findings.py (its items), this file their
command (testkit.main): `octo-feather-lane verdict` checks the form of a code review's labelled
`Finding:` lines (issue-lifecycle #lanes-review-findings, #acceptance-finding-fields,
#acceptance-finding-kind-form; #1588). The shadow labels (#acceptance-finding-shadow) are proved
on a recorded PR's verdict comment by tests/gate/kit/lane_review_resolution.py.

The report is round 2 of PR #1216 as recorded (tests/fixtures/verdict-rounds/round2.md,
`Verdict: blocking`, one block of class unexercised-smoke; lane_verdict_rounds.py's docstring),
each case adding the lines its reviewer would write: `Range: 6eaf8c7b..ffba6ee7` and the
`Finding:` lines it names. The robustness block is lane gh1459's partial-promotion block of
report 168605ef as evidence/gh1586-replay/gh1459.labels.json labels it. Every refusal comes
before verdict reads the PR: the testkit's gh is never called.
"""

from __future__ import annotations

from lane_verdict_rounds import R2, ROUND2_FINDING
from testkit import Scratch, fixture, kit, main

RANGE = "6eaf8c7b..ffba6ee7"
RULE = ROUND2_FINDING.strip()
PLANTED = "planted: a slow smudge filter on z.txt and a SIGKILL of the promote process group"
ROBUST = (
    "Finding: block | class: partial-promotion | kind: robustness | at: octo-feather-lane promote"
    f" | from: a clean lane whose promotion is killed inside the final checkout | {PLANTED}"
    " | fix: recover"
)


def refused(s: Scratch, cases: list[tuple[str, str]]) -> None:
    """Round 2's recorded report with each case's findings (lines) and its Range, posted for PR
    #1216 at ffba6ee7: refused, its stderr holding the case's want, before any gh call."""
    for n, (findings, want) in enumerate(cases):
        p = s.root / f"refused{n}.md"
        p.write_text(fixture("verdict-rounds/round2.md") + findings + f"Range: {RANGE}\n")
        r = s.run(
            [kit("octo-feather-lane"), "verdict", "1216", R2[:12], str(p)], want=1, cwd=s.root
        )
        assert want in r.err, f"{findings!r}: want {want!r}: {r.err}"
    assert s.gh.log() == [], f"a refused verdict called gh: {s.gh.log()}"


def finding_fields(s: Scratch) -> None:
    """issue-lifecycle#acceptance-finding-fields: verdict refuses round 2's blocking report with no
    `Finding: block` line (as recorded, or with its line only quoted or fenced: outside the reader
    scope), and a Finding line missing a field its kind needs, naming the finding and the field;
    nothing written."""
    none = "report says `Verdict: blocking` with no `Finding: block` line"
    refused(
        s,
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
    robust = "a block with a reproduction is robustness whatever it cites"
    refused(
        s,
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


if __name__ == "__main__":
    main(finding_fields, finding_kind_form)
