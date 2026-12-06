# gh1487: spec-pr map and drive cover prior counts and the re-recorded realcase demos

Change: the verify skill's spec-pr feature (`features/spec-pr.md`, `scripts/verify-octo-feather drive spec-pr`) adds the case `prior-counts` (a spec on main with no status file there, one criterion reworded and one added: `--dry-run` prints the body counting new planned, changed planned and prior apart) and moves the realcase cases to the re-recorded demos (new-spec on PR #73, the accepted commit a09d58b5; status-push and skipped-reopen on runs 47546714451 and 47546841373, the rerun writing `pr close` and `pr reopen` only). An agent following the map now drives the prior counts. Not behaviour-neutral: the map's drive instructions changed.

Smoke: .agents/skills/verify-octo-feather/features/spec-pr.md (the cases and gotchas the drive below follows)
Smoke: .agents/skills/verify-octo-feather/scripts/verify-octo-feather (drive spec-pr, the prior-counts case and the re-recorded demos' data)

## Drive at e6bbb13e, clean tree, no model run

`verify-octo-feather launch`, then `verify-octo-feather drive spec-pr`, exit 0, 8 PASS: branch-refused, main-conflict, prior-counts, new-spec, rerun, revision, status-push, skipped-reopen.

- Record `20261205T180243Z-d2180d89` (criterion issue-lifecycle#acceptance-spec-pr, revision e6bbb13e): the implementer's drive.
- Record `20261205T180611Z-0b88b251` (same criterion, revision e6bbb13e): this rework's drive again.

`prior-counts` exit 0: the body's `Criteria: b: 1 new and 1 changed planned (acceptance-four, acceptance-two); 2 prior; 0 existing rows kept as they were (0 built); removed: none.`, the status commit `spec status: prior accepted at <short>, 1 new and 1 changed planned, 2 prior`, the rows prior, planned, prior, planned.
