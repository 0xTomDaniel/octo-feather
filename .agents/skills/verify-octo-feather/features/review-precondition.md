# review-precondition

Criteria:

- [issue-lifecycle#acceptance-finding-recover-seen](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-recover-seen)
- [issue-lifecycle#acceptance-finding-round-count](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-round-count)

Drive criterion: `issue-lifecycle#acceptance-finding-recover-seen`
Drive criterion: `issue-lifecycle#acceptance-finding-round-count`

Owners: the rule, [issue-lifecycle#lanes-review-findings](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-findings); the Finding line's form, the code-review skill (Verdict step, Findings); what verdict refuses, keeps per round, sends and logs, `octo-feather-lane --help` (verdict); the log line's fields, [comms#handoff-kind-precondition](../../../../docs/specs/comms.spec.html#handoff-kind-precondition). The same on lane gh1459's recorded rounds: evidence/gh1586-replay/gh1459.precondition.md.

## Sub-features

Each case's expected output is what `octo-feather-lane --help` (verdict) gives for its input; the drive checks it from the fake gh's store, the testkit Herdr's prompts and the lane log.

- **recover, no seen**: `verdict-recover`, the report in `report-recover`: verdict's exit and stderr, and the store's comments after it.
- **recover, seen**: `verdict-seen`, the report in `report-seen`: the store's comments, what the director received and the lane log's precondition lines after it.
- **next round, same class**: `round-2`, the report in `report-round-2`: the same three observations.
- **rerun**: `round-2-again`, `report-round-2` again: the same three observations.

## How to get to it (user POV)

- A supervisor posts the code reviewer's report with `octo-feather-lane verdict PR HEAD REPORT` from its lane worktree, in its own Herdr pane (agents/supervisor.md).

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-precondition`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-precondition/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-precondition/repo`: `main` (app.py) and lane branch `gh7` two commits on, both pushed to a bare `origin.git` beside it; the reports `report-recover` and `report-seen` range main..the first, `report-round-2` the first..the second.
- **GitHub.** The kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-precondition/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and edits its comment there (`obs.comments`).
- **Herdr.** The testkit Herdr (`tests/gate/kit/testkit/herdr.py` as `herdr` on PATH, its world `scratch/review-precondition/herdr`): director w0:p1, supervisor w1:p1, the caller (`OCTO_FEATHER_ROLE=supervisor`, `HERDR_PANE_ID=w1:p1`); what the director received: `obs.director`. State: `scratch/review-precondition/state` (`director.toml`, `lanes/gh7.toml` naming w1:p1); the lane log's precondition lines: `obs.log`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin, fake store, Herdr world and state go with cleanup.

## Gotchas

- The director is reached through the kit's own `herdr-say --parent` (whom it reaches: the herdr-comms skill), so the drive's state holds a `director.toml`; without it the round-2 cases fail.
