# Prior rows on a real case: Spec Chat's first kit spec PR (#1487)

Rule: issue-lifecycle spec `#spec-status-prior` (a spec already on the default branch, no status file there: each
criterion whose text is unchanged starts prior, the rest planned). Design: #1460 comment 7440983073. The status
written is `scripts/octo-feather-spec-status init`'s (#1486); the counts are the ones `octo-feather-spec-pr` puts
in its body and status commit subject (#1487).

`replay.py` (its docstring owns the steps) clones 0xTomDaniel/spec-chat, fetches PR #25 (`spec/live-loop`, 17
specs), and runs the spec PR's status step in a scratch clone: the accepted commit 7be40b7d with the main the PR
merged (839a9fe5) merged in, `init` per spec, then `check`. Run from the kit root (network for the clone):

    python3 evidence/gh1460-prior/replay.py > evidence/gh1460-prior/replay.out

`replay.out` is its output at this commit. Its numbers come from the kit's public CLI only: `init` writes each
status file and `octo-feather-spec-status show` prints each row's status and the counts; the script splits planned
into new and changed by whether main's spec has the criterion id (its own stdlib HTML read), and compares the totals
with the expected ones below, which come from the issue's text analysis, not the kit's code.

## Result

| | prior | new planned | changed planned | removed |
|---|---|---|---|---|
| expected (ticket #1487) | 666 | 27 | 120 | 1 |
| replay | 665 | 27 | 121 | 1 |

Planned 148, not 147. The one criterion: mockups `#acceptance-reader-prototype`. Its text is the same on main and
at the accepted commit; only its `data-story` attribute changed (`story-reader story-build` on main,
`story-reader` accepted). `init` compares a criterion's element as `scripts/spec_anchors.py` reads it (the same
reading `check` uses for calls and prior text), markup and attributes included, so the element changed and the row
is planned. The expected count compared the text alone. Not forced: which reading is right is the spec's
(`#spec-status-prior` says "text"), so the difference goes to the supervisor.

# The kit's relabel: flipped rows become prior by the set-once path (#1488)

Rule: issue-lifecycle spec `#spec-status-prior` (the set-once path). Owner ruling 2026-12-04 (#1460, comments 7419216272, 7419310256): the
kit's rows PR #1432 flipped to planned with no proof (evidence/gh1410-flip/flip-list, class B3) become prior by one
generated, listed commit. `relabel.py` (its docstring owns the rows and the set) recounts them at the working tree,
never reusing the committed list. Run from the kit root:

    python3 evidence/gh1460-prior/relabel.py list    # prior-list: spec, anchor, reason; prints it with the count
    python3 evidence/gh1460-prior/relabel.py apply   # only on the supervisor's go: its own generated commit

`apply` writes the set in every status file, then runs `scripts/octo-feather-spec-status check docs/specs`; what it
writes, which rows it leaves out and why, and that a second run changes nothing: `relabel.py`'s docstring. The 4 B1
rows of flip-list stay planned (lane gh1460 claims them in qc).

The merge ask on the PR holding that commit: `octo-feather-lane --help` (merge-ask, Reasons: the prior set; #1488).
Its recorded case: realcase PR #77 (tests/gate/kit/lane_merge_prior.py).

## Result

At 657f2e09ebfc (origin/main, the merge base): 89 rows, none left out (comms 21, index 1, issue-lifecycle 12,
judgment 3, overview 2, quality 15, remote 5, roles 12, skills 8, spend 4, templates 6; prototyping none, `prior_at`
alone).
