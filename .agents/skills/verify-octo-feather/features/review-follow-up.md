# review-follow-up

Criteria:

- [issue-lifecycle#acceptance-finding-severe](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-severe)
- [issue-lifecycle#acceptance-finding-follow-up](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-follow-up)

Drive criterion: `issue-lifecycle#acceptance-finding-severe`
Drive criterion: `issue-lifecycle#acceptance-finding-follow-up`

The rule: [issue-lifecycle#lanes-review-findings](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-findings). The Finding line, the `Severe unreachable:` line, what verdict refuses and what follow-up files: `octo-feather-lane --help` (verdict, follow-up). The merge ask's and the digest's line are no case here: tests/gate/kit/lane_verdict_severe.py proves them on recorded runs, and merge-tiers drives both commands.

## Sub-features

- **verdict refuses**: `verdict-recover`, a blocking report whose severe block, its state set by hand, asks `fix: recover`: exit 1, naming the finding and that only a refusal closes it, no comment posted.
- **verdict posts a block**: `verdict`, the same block asking `fix: refuse`: one verdict comment, its header `Verdict: blocking`, the block's `Severe unreachable: ... | closes: refusal of its starting state, with its test` line, `Shadow: 0 of 1 blocks would be notes`, no `Would be note` line.
- **follow-up files**: `follow-up`: one issue filed through the tracker skill's issue-create, titled `Severe unreachable: lost-edit at app.py (PR #<n>)`, its body the Finding line then the report; the comment's line now ends `closes: follow-up issue <n>`, printed on stdout.
- **rerun files nothing**: `follow-up-again`: exit 0, `nothing to file` on stderr, still one issue.

## How to get to it (user POV)

- A supervisor posts the code reviewer's report with `octo-feather-lane verdict PR HEAD REPORT` from its lane worktree (agents/supervisor.md).
- Where a refusal cannot close a severe unreachable block, the supervisor runs `octo-feather-lane follow-up PR` there.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-follow-up`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-follow-up/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-follow-up/repo`: `main` (app.py) and lane branch `gh7` one commit on, both pushed to a bare `origin.git` beside it; the two reports (`report-recover`, `report-refuse`) range main..gh7.
- **GitHub.** The kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-follow-up/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and follow-up edits its comment there, issue-create files the issue there. Each case observes the store's comment bodies (`obs.comments`) and issues (`obs.issues`).
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin and fake store go with cleanup.

## Gotchas

- The fake numbers an issue after the stored issues only (from 901), a PR after issues and PRs: the PR and the issue may share a number; the cases read the issue's number from the store.
- follow-up validates gh's answer against schemas/gh-pr-verdict-comments.schema.json: a fake that stores another comment field fails `follow-up` naming it.
