# gh1638 #1638: post-merge step 2 with no push run on the merge commit, a real case on realcase

Rule: issue-lifecycle #gates-main-moved, #acceptance-no-main-ci-run; `octo-feather-lane --help`, post-merge step 2.
Seen case: #1629 (GitHub dropped the push event of merge 4d108d10 on PR #1620).

## What was made on 0xTomDaniel/octo-feather-realcase (2026-12-09, UTC)

All throwaway, prefixed gh1638 as the repo's README asks; nothing else touched.

- Branch `gh1638-base` from main deee5611: commit 55633f32 changes `.github/workflows/check.yml` there only: push to
  gh1638-base runs `check` unless the push changes only `realcase/gh1638-lane.txt` (`paths-ignore`), and a push whose
  head commit message holds `gh1638-red` fails. Its push run 48202354774: success (before the merge, not containing it).
- Issues #95 (lane A parent, lane key gh95) and #96 (its sub-issue), filed with the github-issues tracker scripts, then
  moved to done with its `issue-done` (what `octo-feather-lane merge`'s done step does).
- Branch `gh1638-lane` (c7b00df3: adds `realcase/gh1638-lane.txt` alone), PR #97 into gh1638-base; its
  pull_request run 48202466186: success.
- `gh pr merge 97 --merge --match-head-commit c7b00df3...` (the command `octo-feather-lane merge` runs): merge commit
  081aa5d7. GitHub started no push run on it: `gh run list --commit 081aa5d7...` `[]` a minute later and at every
  capture (the paths-ignore above; to the kit the same fact as #1629's dropped event: a workflow file at the merge
  commit, no push run on it).
- 5b43d5e5 pushed to gh1638-base (`realcase/gh1638-main.txt`, message holds gh1638-red): push run 48203085008, failure.
- b2f6f29e pushed to gh1638-base (the same file): push run 48203267609, success.

## Recorded (tests/gate/kit/testkit/)

Each tape captured with `testkit/capture.py` (read-only gh) from its scenario under `scenarios/`, at its moment:

- `post-merge-no-ci-1638.json`: after the merge, before any later push: step 1's PR read and step 2's reads
  (shared run list, the merge commit's own list `[]`, the workflow tree, gh1638-base's push runs, the compare).
- `lane-archive-no-ci-1638-none.json`: the same moment, step 2's reads again (the archive's rerun).
- `lane-archive-no-ci-1638-red.json`: after 5b43d5e5's run failed.
- `lane-archive-no-ci-1638-green.json`: after b2f6f29e's run passed: step 2's reads, then steps 3 and 7, the
  archive's reflections, the director report's prior reads, the tickets and PR lists, the teardown unit's PR list.
- `recordings/realcase-1638.bundle`: gh1638-base (b2f6f29e) and gh1638-lane, incremental on
  `spec-pr-realcase.bundle`'s main cac4997b.

Not recorded: `gh pr merge` and the done step's `issue close` (writes; capture records reads only). The test runs the
routine `merge` starts, `octo-feather-lane post-merge 97 <head> --lane gh95`, on the PR merged as above: the
resume path #1629's merge took after gh's error.

## Replay

tests/gate/kit/lane_archive_teardown.py `no_main_ci` (test_lane_archive_no_main_ci), testkit.realcase NO_CI: the
post-merge stops at step 2 (`no push run on merge commit 081aa5d7dd17 within 0s, its workflows
.github/workflows/check.yml: ...`), the director told once; two archives refused with that line, the director not
told again; the third passes step 2, `no push run on merge commit 081aa5d7dd17: check green since in
https://github.com/0xTomDaniel/octo-feather-realcase/actions/runs/48203267609 on b2f6f29ef77c (contains
081aa5d7dd17)`, steps 3-7, archives, the teardown unit ends, the director's second message is the close. gh's call
log equals the four tapes' requests in order.
