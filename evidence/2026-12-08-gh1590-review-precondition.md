# gh1590: verify-octo-feather drives review-precondition (#1590, lane gh1586)

Change: the verify-octo-feather skill gains the `review-precondition` feature (ticket #1590): features/review-precondition.md (Drive criterion lines `issue-lifecycle#acceptance-finding-recover-seen`, `issue-lifecycle#acceptance-finding-round-count`), its features/README.md index line, the SKILL.md description, fakes paragraph and Drive list naming it, and the drive in scripts/verify-octo-feather (commit 05b6f959).

Smoke: .agents/skills/verify-octo-feather/SKILL.md (description, fakes paragraph and Drive list name review-precondition; run below)
Smoke: .agents/skills/verify-octo-feather/features/README.md (index line for review-precondition; run below)
Smoke: .agents/skills/verify-octo-feather/features/review-precondition.md (the recipe the run below follows)
Removed: nothing.

## Recorded live run at head e42942c2

Clean tree at e42942c2 (gh1586-1590), `verify-octo-feather launch`, then:

```
.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-precondition
.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-follow-up
```

Exit 0 each. `PASS review-precondition`: PASS pr-create, verdict-recover, verdict-seen, round-2, round-2-again. Evidence records: 20261208T031930Z-b3c35265 (issue-lifecycle#acceptance-finding-recover-seen), 20261208T031932Z-275b0dd1 (issue-lifecycle#acceptance-finding-round-count); read with `octo-feather-evidence read --criterion <it> --commit e42942c2`. `PASS review-follow-up` (its severe recover block now also named by the seen-link refusal): 20261208T031939Z-f80ef621, 20261208T031940Z-a0b8ebb7. Then `cleanup`.

Observed: verdict-recover exit 1, no comment, stderr naming the finding, ``asks `fix: recover` with no `seen: <url>` `` and ``ask `fix: refuse` ``; verdict-seen posts one comment whose round 1 carries `  - Robustness blocks: half-written`, the director's pane receiving nothing; round-2 the director's pane w0:p1 receiving one `narrow the precondition: class half-written, 2 rounds, PR #<n> (...)`, the lane log one `precondition` line (pr, class, rounds 2, head); round-2-again the same one message and one line.
