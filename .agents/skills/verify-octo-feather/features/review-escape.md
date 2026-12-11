# review-escape

Criteria:

- [issue-lifecycle#acceptance-escape-scope](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-escape-scope)
- [issue-lifecycle#acceptance-escape-seen](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-escape-seen)
- [issue-lifecycle#acceptance-escape-clear](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-escape-clear)
- [comms#acceptance-report-review-notes](../../../../docs/specs/comms.spec.html#acceptance-report-review-notes)

Drive criterion: `issue-lifecycle#acceptance-escape-scope`
Drive criterion: `issue-lifecycle#acceptance-escape-seen`
Drive criterion: `issue-lifecycle#acceptance-escape-clear`
Drive criterion: `comms#acceptance-report-review-notes`

Owners: the rule, [issue-lifecycle#lanes-review-findings](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-findings); the Finding line's form, the code-review skill (Verdict step, Findings); what verdict labels and logs, `octo-feather-lane --help` (verdict, Escapes); what escape records, clears and refuses, `octo-feather-lane --help` (escape); the report's lines, `octo-feather-lane --help` (report); the log lines' fields, [comms#handoff-kind-escape](../../../../docs/specs/comms.spec.html#handoff-kind-escape) and [comms#handoff-kind-shadow](../../../../docs/specs/comms.spec.html#handoff-kind-shadow).

## Sub-features

Each case's expected output is what `octo-feather-lane --help` gives for its input; the drive checks it from the fake gh's store, the lane logs and the report's stdout.

- **record by hand**: `escape-record`, lane gh8, its class and app.py, a link: the lane logs' escape and shadow lines after it.
- **scope**: `verdict-scope`, the report in `report-scope` (two hand-set blocks of that class, at app.py:2 and notes.txt): the store's comments and the lane logs.
- **seen**: `verdict-seen`, the report in `report-seen` (the next round, that class at notes.txt with a seen link): the same two observations.
- **clear off main**: `clear-off-main`, the lane's first commit: exit, stderr, the lane logs.
- **clear**: `clear`, a commit on main changing app.py: the lane logs.
- **report**: `report`: its review notes and escapes lines.

## How to get to it (user POV)

- A supervisor posts the code reviewer's report with `octo-feather-lane verdict PR HEAD REPORT`, and records or clears an escape with `octo-feather-lane escape`, from its lane worktree in its own Herdr pane (agents/supervisor.md); the director reads `octo-feather-lane report`.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-escape`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-escape/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-escape/repo`: `main` (app.py, notes.txt) and lane branch `gh7` two commits on, pushed to a bare `origin.git` beside it, origin/HEAD set to main; the `clear` case first pushes one more commit to main.
- **GitHub.** The kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-escape/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and edits its comment there (`obs.comments`).
- **Herdr.** The testkit Herdr (`tests/gate/kit/testkit/herdr.py` as `herdr` on PATH, its world `scratch/review-escape/herdr`): director w0:p1, supervisor w1:p1, the caller. State: `scratch/review-escape/state` (`director.toml`, `lanes/gh7.toml` naming w1:p1, `lanes/gh8.toml`); the lane logs' escape and shadow lines: `obs.log`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin, fake store, Herdr world and state go with cleanup.

## Gotchas

- `verdict-seen` is the lane's second round on the same class, so verdict also tells the director to narrow the precondition (review-precondition); the drive's state holds a `director.toml` for that.
