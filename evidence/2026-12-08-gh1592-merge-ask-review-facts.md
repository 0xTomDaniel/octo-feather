# gh1592: verify-octo-feather drives the merge ask's review facts (#1592, lane gh1586)

Change: merge-ask-proof gains its last case, `review-facts` (ticket #1592): features/merge-ask-proof.md (criterion link and Drive criterion line `issue-lifecycle#acceptance-merge-ask-review-facts`, the sub-feature and the Lane log paragraph) and the drive in scripts/verify-octo-feather (commit 335df7f9).

Smoke: .agents/skills/verify-octo-feather/features/merge-ask-proof.md (the recipe the run below follows)
Removed: nothing.

## Recorded live run at head ae998f78

Clean tree at ae998f78 (gh1586-1592 on gh1586 5dde2414), `verify-octo-feather launch`, then:

```
.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive merge-ask-proof
```

Exit 0. `drive merge-ask-proof PASS`: PASS full-proof-no-pass, brownfield-full-1, brownfield-full-2, full-proof-after-integrate, gate-budget-over, reprove-missing, reprove-proved, review-facts. Evidence records: 20261208T122627Z-38344d85 (issue-lifecycle#acceptance-merge-ask-full-proof), 20261208T122628Z-e7a7b52b (issue-lifecycle#acceptance-brownfield-full), 20261208T122629Z-a2aaa387 (issue-lifecycle#acceptance-merge-ask-gate-budget), 20261208T122630Z-43c1be6d (issue-lifecycle#acceptance-merge-ask-review-facts); read with `octo-feather-evidence read --criterion <it> --commit ae998f78`.

Observed (review-facts): the ask passes; after `Review rounds`, `Review facts (beside the review verdict, issue-lifecycle #lanes-review-findings):` then `- code reviewer runs: 3 (lane gh534's hand-off log, review lines; its code-reviewer spawn lines: 1)`, `- blocking runs: 2 (its blocking code-review finding lines: 1)`, `- resolution reviews: 0 (the PR's verdict --resolution comments)`, `- would-be notes: 1 (the lane's shadow lines for PR #9): half-written 1`.

## Demo: PR #1475

`scripts/octo-feather-lane merge-ask 1475 --status docs/specs/prototyping.status.json` at c22cec94 on this box: exit 1 (PR #1475 is merged: its base origin/main now holds its commits, its head's check skipped, no full pass recorded on its head), and on stderr, after `Gate time`, the block for lane gh1459: `- code reviewer runs: 0 (lane gh1459's hand-off log, review lines; its code-reviewer spawn lines: 25)`, `- blocking runs: 0 (its blocking code-review finding lines: 14)`, `- resolution reviews: 6 (the PR's verdict --resolution comments)`, `- would-be notes: 0 (the lane's shadow lines for PR #1475)`. gh1459 logged no `review` line (its supervisor predates them) and no `shadow` line (verdict wrote none before #1588), hence the zeros beside the spawn and finding counts.
