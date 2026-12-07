# gh1485 merge-ask reads status-file merges by the row rule (#1485, parent #1477)

Rule: issue-lifecycle spec `#spec-status-file`, criteria `#acceptance-status-rows-prove`, `#acceptance-status-rows-hand`;
merge-ask's part: `octo-feather-lane --help`, merge-ask, Status files. git 2.43.0.

## The recorded real case (PR 76, 0xTomDaniel/octo-feather-realcase)

tests/gate/kit/merge_ask_status_rows.py, tape testkit/recordings/merge-ask-status-rows-1485.json, run with no merge
driver in the caller's env (`env -u GIT_CONFIG_COUNT`):

- head M (driver-settled merge of main after the judged head J): exit 1, exactly two items, `prove again:
  demo#acceptance-a` and `demo#acceptance-b`; the Judged proof reads M as `clean merge of main 9c08fe59ff16: lane
  hunks identical`. `octo-feather-lane resolution M`: `changes nothing beyond git's automatic merge`.
- head Q (qc's status-only commit judging M): exit 0, the section printed.
- head X (the same merge without the driver, the status file kept the lane's by hand): exit 1, `Judged: merge
  42d836336843 ... holds status rows other than the row rule writes ...: docs/specs/demo.status.json acceptance-a:
  the merge holds {...record 20261205T000002Z...}, the row rule writes {...record 20261205T000003Z...}; ...
  acceptance-b: ...`; no `resolved a conflict`, no `beyond git's automatic merge`.
- Old merge_ask.py on the same tests: both fail (X read as `resolved a conflict`).

## The kit's four hand-resolved status merges (#1484's evidence)

`merge_ask._merge` on each merge, read-only, run from this worktree. Each merge's own tree predates
`merge=octo-status`, so with attributes from the merge's own tree (the rule) each reads as before: a conflict, a
resolution owing review. With attributes from HEAD (git's `--attr-source` swapped to HEAD in a one-off wrapper, as
#1484's evidence read them):

| merge | conflict | rows both sides changed (reprove) | hand rows |
|---|---|---|---|
| 5ae2e0cc | no | 1 | 0 |
| 57b5b21b | no | 109 | 0 |
| 69fcd7f2 | no | 103 | 1: issue-lifecycle acceptance-merge-guard-qc-status |
| d00d497a | yes, lane-start.md and lane_start.py only | 106 | 5: comms acceptance-real-blocker, issue-lifecycle acceptance-ticket-skills, acceptance-tier-three-waits, roles acceptance-codemode-every-role, acceptance-general-worker-no-implementation |

319 rows both sides changed and the six differing rows: exactly #1484's table
(evidence/2026-12-05-gh1484-status-merge-driver.md).
