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
