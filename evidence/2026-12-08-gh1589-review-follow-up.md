# gh1589: verify-octo-feather drives review-follow-up (#1589, lane gh1586)

Change: the verify-octo-feather skill gains the `review-follow-up` feature (ticket #1589): features/review-follow-up.md (Drive criterion lines `issue-lifecycle#acceptance-finding-severe`, `issue-lifecycle#acceptance-finding-follow-up`), its features/README.md index line, the SKILL.md description, fakes paragraph and Drive list naming it, and the drive in scripts/verify-octo-feather (commit c7c219c4); the kit's offline fake gh (tests/fixtures/tracker-gh) edits a stored comment (`api -X PATCH .../issues/comments/ID`).

Smoke: .agents/skills/verify-octo-feather/SKILL.md (description, fakes paragraph and Drive list name review-follow-up; run below)
Smoke: .agents/skills/verify-octo-feather/features/README.md (index line for review-follow-up; run below)
Smoke: .agents/skills/verify-octo-feather/features/review-follow-up.md (the recipe the run below follows)
Removed: nothing.

## Recorded live run at head 4a302320

Clean tree at 4a302320 (gh1586-1589 after merging origin/main 1cd60b46), `verify-octo-feather launch`, then:

```
.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-follow-up
```

Exit 0, `PASS review-follow-up`: PASS pr-create, verdict-recover, verdict, follow-up, follow-up-again. Evidence records: 20261208T010247Z-3e7005e9 (issue-lifecycle#acceptance-finding-severe), 20261208T010248Z-9fafa9ec (issue-lifecycle#acceptance-finding-follow-up); read with `octo-feather-evidence read --criterion <it> --commit 4a302320`. Then `cleanup`.

Excerpts from record 20261208T010248Z-9fafa9ec: the fake store holds one issue, number 901, titled `Severe unreachable: lost-edit at app.py (PR #901)`, its body the Finding line then the report; the verdict comment's header line `Severe unreachable: lost-edit | at: app.py | ... | closes: follow-up issue 901`; follow-up-again: exit 0, stdout empty, stderr `follow-up: nothing to file: PR #901's verdict comment has no open severe unreachable block (1 closed by a follow-up issue already)`.

## Rerun at 42b9e589 (review round 3)

The feature file and README line rewritten to coverage pointing to the rule and `--help` (review round 3, duplicated-rule); follow-up now also reads resolution verdicts.

Smoke: .agents/skills/verify-octo-feather/features/README.md (index line rewritten; run below)
Smoke: .agents/skills/verify-octo-feather/features/review-follow-up.md (Sub-features rewritten; the recipe the run below follows)

Clean tree at 42b9e589, `launch`, `drive review-follow-up`, `cleanup`: exit 0, `PASS review-follow-up` (pr-create, verdict-recover, verdict, follow-up, follow-up-again PASS). Evidence records: 20261208T052915Z-b758a4bd (issue-lifecycle#acceptance-finding-severe), 20261208T052916Z-7d9d9fd8 (issue-lifecycle#acceptance-finding-follow-up).
