# review-record

Criteria:

- [issue-lifecycle#acceptance-verdict-check-replaced](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-verdict-check-replaced)
- [issue-lifecycle#acceptance-verdict-proxy-standing](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-verdict-proxy-standing)
- [issue-lifecycle#acceptance-verdict-withdrawn](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-verdict-withdrawn)
- [issue-lifecycle#acceptance-verdict-withdraw-refused](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-verdict-withdraw-refused)
- [issue-lifecycle#acceptance-verdict-earlier-form](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-verdict-earlier-form)

Drive criterion: `issue-lifecycle#acceptance-verdict-check-replaced`
Drive criterion: `issue-lifecycle#acceptance-verdict-proxy-standing`
Drive criterion: `issue-lifecycle#acceptance-verdict-withdrawn`
Drive criterion: `issue-lifecycle#acceptance-verdict-withdraw-refused`
Drive criterion: `issue-lifecycle#acceptance-verdict-earlier-form`

Owners: the rule, [issue-lifecycle#lanes-review-record](../../../../docs/specs/issue-lifecycle.spec.html#lanes-review-record); the Check and Withdrawn lines' form, the code-review skill (Verdict step, Report fields); what verdict refuses and writes, and what merge-ask reads, `octo-feather-lane --help` (verdict, Review rounds; merge-ask).

## Sub-features

Each case's expected output is what `octo-feather-lane --help` (verdict, merge-ask) gives for its input; the drive checks it from the fake gh's store and merge-ask's stdout.

- **round 1, proxy at a line**: `verdict-round-1`, the report in `report-round-1` (blocking, `Check: app.py:1: ... | class: proxy`): the store's comments after it.
- **clear round leaving the proxy standing**: `verdict-proxy-standing`, the report in `report-round-2-none` (clear, `Checks: none`): verdict's exit and stderr (the check as round 1 recorded it, its round, the way out), and the store's comments, unchanged.
- **clear round classing it again**: `verdict-round-2`, the report in `report-round-2` (clear, `Check: app.py: ... | class: exact`): the comment's header holds the check once, exact; its rounds keep each line as written.
- **merge-ask reads the record**: `merge-ask`, the posted comment in the PR snapshot (`obs.comment`): passes, `Review check classes` the exact line alone.
- **a comment posted before the rule**: `merge-ask-posted-before`, the same comment with both lines in its header, as the verdict before #1898 wrote it (`obs.comment`): the same.
- **a criterion named by mistake**: `verdict-prior-named`, the report in `report-prior` (round 2's range, its check again, `Prior affected: demo#acceptance-add`): round 2 replaced, the header naming the criterion; `merge-ask-prior-named` on that comment: fails, naming it.
- **the criterion withdrawn**: `verdict-prior-withdrawn`, the report in `report-withdrawn` (the same range, `Prior affected: none`, `Withdrawn: demo#acceptance-add | reason: ...`): the header's `Prior affected: none`, round 2 holding the withdrawal with its reason and the round that named it; `merge-ask-prior-withdrawn`: passes, its review rounds showing it.
- **a withdrawal of what no round named**: `verdict-withdraw-refused`, the report in `report-withdraw-other`: verdict's exit and stderr (the entries the record holds, each with the line to write), and the store's comments, unchanged.
- **a report of the earlier form**: lane gh10's second PR (`pr-create-earlier`); `verdict-earlier-form`, the result file `state/octo-feather/lanes/gh10.results/S-review-1.md` passed whole, kept as the kit before #1900 kept a report (no form recorded): blocking, `Checks: none`, no `Finding:` line; verdict's stderr names the earlier form and the comment (`obs.comment`) holds round 1 as `full (earlier form)`.
- **the fix's review after it**: `verdict-earlier-fix`, the report in `report-fix` (clear, a delta from round 1's head): the comment holds both rounds.
- **the same text of the current form**: `reviewer-spawn` and `reviewer-report` keep the same blocking text through `octo-feather-handoff spawn --caller w9:p1` and `report` (as the reviewer's session S-review-2); `verdict-current-form`, its result file passed: refused for its missing `Finding: block` line, the comment unchanged.

## How to get to it (user POV)

- A supervisor posts each code review report with `octo-feather-lane verdict PR HEAD REPORT` from its lane worktree, then runs `octo-feather-lane merge-ask PR` (agents/supervisor.md); REPORT is its reviewer's result file, or the report cut from it.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive review-record`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/review-record/`.

- **Scratch target.** `$VERIFY_OCTO_FEATHER_RUN_DIR/scratch/review-record/repo`: `main` (app.py, a justfile whose `check` is its own gate) and lane branch `gh9` two commits on, both pushed to a bare `origin.git` beside it; `report-round-1` ranges main..the first, the round 2 reports the first..the second. The full gate pass on the lane head is recorded with `octo-feather-gate record` before the merge-ask cases.
- **GitHub.** Verdict cases: the kit's offline fake gh (`tests/fixtures/tracker-gh`, first on PATH, its store `scratch/review-record/gh.json`, repo `o/r`): `pr-create` opens the draft PR, verdict posts and edits its comment there (`obs.comments`). Merge-ask cases: the kit's offline read-only gh (`.agents/skills/github-pr/scripts/gh`, first on PATH), its snapshot `scratch/review-record/snap` holding the PR with that comment. State: `scratch/review-record/state`, lane gh10's record naming `w9:p1` (the earlier-form cases' HERDR_PANE_ID) its supervisor.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged; the scratch target, origin, fake store, snapshot and state go with cleanup.

## Gotchas

- The merge-ask cases read the comment from the snapshot, not the verdict's store: the drive copies the posted comment there, so a verdict case that fails leaves the merge-ask cases reading the last comment posted.
