# #1335, dropped: merge_ask.py's shared helpers into small modules

## What it did

Design #1274 comment 7232729794, section 6, commit 4. The review, tickets, report, reflect and ci-start command
groups loaded merge_ask.py for small helpers. A `helpers` step in split.py worked out what those groups read from
merge_ask.py (29 roots; 71 statements with everything those read). It moved them, text unchanged, to three modules
that merge_ask.py imports back:
- scripts/pr_git.py: git facts, the full pass, pr_commits.
- scripts/pr_report.py: the review comment and report parsers, the review rounds.
- scripts/gate_time.py: the gate budget readers, bad_checks, stamp, and ReportSources.TREND.

Every scripts/ importer was rewritten, so merge-ask no longer loaded lane_reporting.py. Behaviour stayed
byte-identical: check.py all ok (with a helpers check: 532 names resolve to the same object), prove.py all same,
`fields -` the same JSON as main, just fast green, 13 parity patches re-anchored.

## Before and after

Stale counts: covers/counts.md, its last section. Same main f7f16367, same 60 PRs. After: merge_ask.py's hunks in
old PRs placed onto the new modules, as the hub's are.

| measure | before #1335 | after #1335 |
|---|---|---|
| (c'') stale (PR, criterion) pairs | 2134 | 2113 (-21, -1.0%) |
| (c'') median / p90 / max per PR | 38 / 70 / 88 | 37 / 70 / 88 |
| (c'') pairs through lane files alone | 247 | 227 |
| (c') stale pairs | 2148 | 2127 |

Covers by module, (c''):

| file | criteria listing it, before | after | stale pairs it reaches, before | after |
|---|---|---|---|---|
| scripts/merge_ask.py | 37 | 11 | 407 | 99 |
| scripts/lane_reporting.py | 36 | 25 | 396 | 275 |
| scripts/gate_time.py | - | 36 | - | 324 |
| scripts/pr_git.py | - | 13 | - | 104 |
| scripts/pr_report.py | - | under the top 15 | - | under the top 15 |

Overlaps (covers/collide.md, c''): all files 265 pairs before, 265 after; scripts/ 87 before, 85 after; through
merge_ask.py 20 before, 16 after.

Launch per group (covers/launch.md: median CPU ms per launch, 20 launches each, interleaved):

| command | split | split + #1335 |
|---|---|---|
| review: fields - | 131 | 94 |
| review: verdict refusal | 133 | 104 |
| tickets | 137 | 92 |
| report | 129 | 97 |
| reflect refusal | 140 | 98 |
| seam 1 | 130 | 81 |
| merge-ask (still loads merge_ask.py) | 119 | 126 |

At test level the saving is within noise. For example test_lane_tickets runs 65 launches and its CPU is 39.2 s on
split against 37.9 s with #1335, with a run-to-run spread of 2 to 9 s.

## Decision

Dropped by the director. The per-launch gain of 29 to 49 ms does not show at test level. The stale count moves by
only -1%. And the move adds gate_time.py, which 36 criteria load: merge_ask.py imports it, so every merge-ask
criterion still covers it.

## Where the code lives

Branch gh1274-1335 at 5c8d52bf (on origin), commits e46121ae..5c8d52bf:
- e46121ae: codemod helpers step, checks, probe, retarget.
- a17be240: codemod output, parity retarget.
- 9e96c717: qc covers regen.
- cfbf5a24: counts, overlaps, demo.
- 1ed7fea6: merge of gh1274.
- 5c8d52bf: final_move_cost.

Of it, only check.py's static laziness part (it runs scripts/check-lane-dispatch instead of restating the rule)
comes onto the lane, on branch gh1274-1335-ev, with final_move_cost.py rerun at the gh1274 tip
(final-move-cost.md).
