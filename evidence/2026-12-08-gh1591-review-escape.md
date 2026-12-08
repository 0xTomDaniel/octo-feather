# gh1591: verify-octo-feather drives review-escape (#1591, lane gh1586)

Change: the verify-octo-feather skill gains the `review-escape` feature (ticket #1591): features/review-escape.md (Drive criterion lines `issue-lifecycle#acceptance-escape-scope`, `issue-lifecycle#acceptance-escape-seen`, `issue-lifecycle#acceptance-escape-clear`, `comms#acceptance-report-review-notes`), its features/README.md index line, the SKILL.md fakes paragraph and Drive list naming it, and the drive in scripts/verify-octo-feather (commit 72853dd6).

Smoke: .agents/skills/verify-octo-feather/SKILL.md (fakes paragraph and Drive list name review-escape; run below)
Smoke: .agents/skills/verify-octo-feather/features/README.md (index line for review-escape; run below)
Smoke: .agents/skills/verify-octo-feather/features/review-escape.md (the recipe the run below follows)
Removed: nothing.

## Recorded live run at head c03b2f75

Clean tree at c03b2f75 (gh1586-1591, gh1586 merged), `verify-octo-feather launch`, then:

```
.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-escape
```

Exit 0. `PASS review-escape`: PASS pr-create, escape-record, verdict-scope, verdict-seen, clear-off-main, clear, report. Evidence records: 20261208T083158Z-ecfa454d (issue-lifecycle#acceptance-escape-scope), 20261208T083159Z-343b8dec (issue-lifecycle#acceptance-escape-seen), 20261208T083159Z-52271bfb (issue-lifecycle#acceptance-escape-clear), 20261208T083200Z-75f60d74 (comms#acceptance-report-review-notes); read with `octo-feather-evidence read --criterion <it> --commit c03b2f75`.

Observed: escape-record one escape line in gh8's log; verdict-scope one comment, its header one `Would be note:` line and `Shadow: 1 of 2 blocks would be notes`, gh7's log one shadow line at notes.txt; verdict-seen one escape line at notes.txt with the seen link in gh7's log (and the director told to narrow the precondition, round 2 on the same class); clear-off-main exit 1, `commit <j1> is not on origin/main, the default branch`, nothing logged; clear one escape line with commit in gh8's log; report `lane gh7 class partial-promotion: notes 0, would-be notes 1, escapes 1`, `lane gh8 ...: escapes 1`, `open: class partial-promotion at notes.txt, seen ...`, `cleared: class partial-promotion at app.py by <12 hex>`.

## Demo: the session's own report

`scripts/octo-feather-lane report` on this box's session state at c03b2f75: exit 0, the block `review notes (per open lane and class: notes, would-be notes, escapes; hand-off logs):` with one line per open lane and class (e.g. `lane gh1586 class duplicated-rule: notes 2, would-be notes 0, escapes 0`), then `escapes: none`; last line `unread: none`.
