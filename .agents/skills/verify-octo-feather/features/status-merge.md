# status-merge

Criteria:

- [issue-lifecycle#acceptance-status-rows-merge](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-status-rows-merge)
- [issue-lifecycle#acceptance-status-rows-refuse](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-status-rows-refuse)

Drive criterion: `issue-lifecycle#acceptance-status-rows-merge`
Drive criterion: `issue-lifecycle#acceptance-status-rows-refuse`

## Sub-features

- `demo` `octo-feather-spec-status merge BASE OURS THEIRS PATH` on three status files, settling by the row rule.
- `demo-refused` the same command on rows the two sides moved to different statuses and two different `prior_at`.
- `merge` a real `git merge main` on a lane, the driver's config from a role launch's env, the kit's `.gitattributes`.
- `merge-refused` the same merge where the rule refuses.

## How to get to it (user POV)

- A supervisor or worker, in a pane `pi-role` launched, runs `git merge main` (or `just integrate` does): every launch's env carries the driver's git config (`pi-role --help`, Merge driver), and `.gitattributes` names `docs/specs/*.status.json merge=octo-status`. The rule and its refusals: `octo-feather-spec-status --help`, merge.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive status-merge`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/status-merge/`; each case's status file after it as `<case>.obs.after`, a merge's conflicted files as `<case>.obs.conflicted`. The run's stdout shows each case's command, exit, stdout and stderr, and the file after it in full.

Base rows: a and b built, c and d planned. Main proves a and b again and builds d; the lane proves a and b again and builds c. Apart: main removes b and sets `prior_at` 1111111; the lane puts b back to planned and sets `prior_at` 2222222.

- **Demo** (`demo`). In a scratch dir holding base.json, lane.json, main.json: `octo-feather-spec-status merge base.json lane.json main.json docs/specs/demo.status.json`. Observe exit 0; lane.json holds main's a, b and d and the lane's c; stderr names a and b as taken from main, never c or d.
- **Demo refused** (`demo-refused`). The same on the apart files. Observe exit 1; stderr names b with `ours (the lane) planned, theirs (main) absent` and `prior_at` with both values; lane.json holds git's conflict markers.
- **Merge** (`merge`). A scratch repo with the kit's `.gitattributes`, branches main and lane as in Demo; with the env `pi-role --print-env agents/implementer.md` printed (its `GIT_` lines, as `.cmd` shows), `git merge --no-edit main` on lane. Observe exit 0, no file conflicted, the rows as in Demo, a and b named.
- **Merge refused** (`merge-refused`). The same with the apart branches. Observe a non-zero exit, `docs/specs/demo.status.json` the conflicted file with git's markers, the refusal lines as in Demo refused.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- git reads attributes from the checkout doing the merge: a lane made before the attribute gets the driver after its first merge of main (evidence/2026-11-28-gh1370-union-merge.md, A lane made before this change).
- A git run without the driver's config falls back to its text merge, silently.
