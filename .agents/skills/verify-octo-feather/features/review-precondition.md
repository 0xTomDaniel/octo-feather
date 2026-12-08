# review-precondition

Criteria:

- [issue-lifecycle#acceptance-finding-recover-seen](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-recover-seen)
- [issue-lifecycle#acceptance-finding-round-count](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-finding-round-count)

Drive criterion: `issue-lifecycle#acceptance-finding-recover-seen`
Drive criterion: `issue-lifecycle#acceptance-finding-round-count`

The rule: [issue-lifecycle#lanes-review-findings](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-findings), a precondition before recovery; the lane log line: [comms#handoff-kind-precondition](../../../../docs/specs/comms.spec.html#handoff-kind-precondition). What verdict refuses, keeps per round and sends: `octo-feather-lane --help` (verdict, Precondition first). The same on lane gh1459's recorded rounds: tests/gate/kit/lane_verdict_precondition.py, evidence/gh1586-replay/gh1459.precondition.md.

## Sub-features

- **recover refused**: `verdict-recover`, a blocking report whose robustness block (its state reached by a public command) asks `fix: recover` with no seen link: exit 1, naming the finding and `fix: refuse` as the fix to ask for, no comment posted.
- **recover with a seen link posts**: `verdict-seen`, the same block with `| seen: <url>`: one verdict comment, its round keeping `  - Robustness blocks: half-written`; nothing sent, nothing logged (one round).
- **second round tells the director**: `round-2`, the delta round blocking on the same class (`fix: refuse`): the director's pane receives one `narrow the precondition: class half-written, 2 rounds, PR #<n> (...)`, the lane log one `precondition` line (pr, class, rounds 2, head).
- **rerun tells nothing more**: `round-2-again`, the same round again: still one message, one line.

## How to get to it (user POV)

- A supervisor posts the code reviewer's report with `octo-feather-lane verdict PR HEAD REPORT` from its lane worktree, in its own Herdr pane (agents/supervisor.md); the director gets the message there.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-precondition`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-precondition/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-precondition/repo`: `main` (app.py) and lane branch `gh7` two commits on, both pushed to a bare `origin.git` beside it; the reports `report-recover` and `report-seen` range main..the first, `report-round-2` the first..the second (a delta round).
- **GitHub.** The kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-precondition/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and edits its comment there (`obs.comments`).
- **Herdr.** The testkit Herdr (`tests/gate/kit/testkit/herdr.py` as `herdr` on PATH, its world `scratch/review-precondition/herdr`): director w0:p1, supervisor w1:p1 (the caller: `OCTO_FEATHER_ROLE=supervisor`, `HERDR_PANE_ID=w1:p1`); what the director received: `obs.director`. State: `scratch/review-precondition/state` (`director.toml`, `lanes/gh7.toml` naming w1:p1); the lane log's precondition lines: `obs.log`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin, fake store, Herdr world and state go with cleanup.

## Gotchas

- The message goes through the kit's own `herdr-say --parent` (a supervisor's parent: the director pane in director.toml); a world with no director.toml sends it nowhere and verdict exits 1 naming herdr-say's failure.
