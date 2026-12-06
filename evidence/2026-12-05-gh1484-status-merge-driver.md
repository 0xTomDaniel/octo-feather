# gh1484 status-file merge driver: replay on real merges (#1484, parent #1477)

Rule: issue-lifecycle spec `#spec-status-file`, criteria `#acceptance-status-rows-merge`, `#acceptance-status-rows-refuse`;
the row rule: `octo-feather-spec-status --help`, merge. Design: https://github.com/0xTomDaniel/octo-feather/issues/1477#issuecomment-7441016384
(sections 1, 2, 4). Driver at the commit holding this file; git 2.43.0. Both scripts beside this file are read-only on
the repo (git show, merge-base, merge-tree), run from the kit worktree.

## The four real merges, row by row

`2026-12-05-gh1484-replay-driver.py <kit>/scripts/octo-feather-spec-status 5ae2e0cc50 57b5b21bef 69fcd7f2bf d00d497a4c`:
for each merge, each `docs/specs/*.status.json` both parents changed since their merge base, the driver runs on the
base, first parent (ours, the lane) and second parent (theirs, main) blobs, and its output is compared with the
committed merge's file.

| merge | status files | rows both sides changed | driver row = hand row | file byte-equal |
|---|---|---|---|---|
| 5ae2e0cc (gh1410-1448 takes #1449) | 1 | 1 | 1 | 1 of 1 |
| 57b5b21b (gh1450 takes 16884eae) | 5 | 109 | 109 | 5 of 5 |
| 69fcd7f2 (gh1458 takes #1455) | 5 | 103 | 103 | 4 of 5 |
| d00d497a (gh1459 takes #1455) | 7 | 106 | 106 | 4 of 7 |
| total | 18 | 319 | **319 of 319** | 14 of 18 |

Every driver run exits 0; each row both sides changed is printed as taken from main (319 lines, stderr).

The four files that differ, differ only in rows one side changed, where the rule's case 1 (git's three-way, by row)
keeps the changed side, and git's own text merge (`git merge-tree` with no driver) keeps the same value outside its
conflict hunks; the hand resolution replaced them with main's (or, once, a third value):

- 69fcd7f2 issue-lifecycle `acceptance-merge-guard-qc-status`: base absent, lane built (record 20261204T211042Z-5d2c2205,
  the lane's own qc commit fa06d399), main absent. Driver: the lane's built row. Hand: planned, a value neither side
  holds (the merge message: "the lane's planned row ... kept").
- d00d497a comms `acceptance-real-blocker`, issue-lifecycle `acceptance-ticket-skills`, roles
  `acceptance-general-worker-no-implementation`: base built, lane planned, main unchanged. Driver: the lane's planned.
  Hand: main's built.
- d00d497a issue-lifecycle `acceptance-tier-three-waits`, roles `acceptance-codemode-every-role`: base built, lane
  re-proved (new record), main unchanged. Driver: the lane's record. Hand: the base's.

d00d497a is on the local branch gh1459-main only; origin/gh1459 has none of #1455 yet and still holds the lane's
values of those five rows, the driver's result.

With the driver configured (`git -c merge.octo-status.driver=... merge-tree --write-tree`, attributes from this
worktree's `.gitattributes`): 5ae2e0cc and 57b5b21b give exactly the committed tree; 69fcd7f2 differs from it only in
issue-lifecycle.status.json (the row above); d00d497a still conflicts, in two files that are not status files
(`.agents/skills/verify-octo-feather/features/lane-start.md`, `tests/gate/kit/lane_start.py`).

## The last 40 main-into-lane merges

`2026-12-05-gh1484-replay40.py 6421c3b5` is the supervisor's `/tmp/gh1477/replay.py` with one change: with `DRV` set,
each `git merge-tree` gets `-c merge.octo-status.driver=$DRV`. PR #1432 = 6421c3b5.

| | merges | conflicted, text merge | conflicted, driver | status-file conflict, text merge | status-file conflict, driver |
|---|---|---|---|---|---|
| before #1432 | 34 | 4 | 3 | 1 (5ae2e0cc) | 0 |
| since #1432 | 6 | 5 | 3 | 3 (57b5b21b, 69fcd7f2, d00d497a; 16 files) | 0 |

The merges still conflicted with the driver conflict only in files that are not status files: 013dc9fa, 02358914,
f4fe0212 before; a0003b67, 5f32e4ac, d00d497a since.
