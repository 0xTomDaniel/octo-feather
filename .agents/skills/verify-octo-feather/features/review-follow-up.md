# review-follow-up

Criteria:

- [issue-lifecycle#acceptance-finding-severe](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-severe)
- [issue-lifecycle#acceptance-finding-follow-up](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-follow-up)

Drive criterion: `issue-lifecycle#acceptance-finding-severe`
Drive criterion: `issue-lifecycle#acceptance-finding-follow-up`

The rule: [issue-lifecycle#lanes-review-findings](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-findings). The Finding line, the `Severe unreachable:` line, what verdict refuses and what follow-up files: `octo-feather-lane --help` (verdict, follow-up). The merge ask's and the digest's line and follow-up on a resolution verdict are no case here: tests/gate/kit/lane_verdict_severe.py proves them on recorded runs, and merge-tiers drives merge-ask and digest.

## Sub-features

Each case's expected output is what `octo-feather-lane --help` (verdict, follow-up) gives for its input; the drive checks it from the fake gh's store.

- **verdict refusal**: `verdict-recover`, the report in `report-recover`: verdict's exit and stderr, and the store's comments after it.
- **verdict post**: `verdict`, the report in `report-refuse`: the posted comment's header.
- **follow-up filing**: `follow-up`: the store's issues and the comment's header after it, and follow-up's stdout.
- **follow-up rerun**: `follow-up-again`: its exit and stderr, and the store's issue count.

## How to get to it (user POV)

- A supervisor posts the code reviewer's report with `octo-feather-lane verdict PR HEAD REPORT` from its lane worktree (agents/supervisor.md).
- The supervisor runs `octo-feather-lane follow-up PR` there (when: the rule above).

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-follow-up`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-follow-up/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-follow-up/repo`: `main` (app.py) and lane branch `gh7` one commit on, both pushed to a bare `origin.git` beside it; the two reports (`report-recover`, `report-refuse`) range main..gh7.
- **GitHub.** The kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-follow-up/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and follow-up edits its comment there, issue-create files the issue there. Each case observes the store's comment bodies (`obs.comments`) and issues (`obs.issues`).
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin and fake store go with cleanup.

## Gotchas

- The fake numbers an issue after the stored issues only (from 901), a PR after issues and PRs: the PR and the issue may share a number; the cases read the issue's number from the store.
- follow-up validates gh's answer against schemas/gh-pr-verdict-comments.schema.json: a fake that stores another comment field fails `follow-up` naming it.
