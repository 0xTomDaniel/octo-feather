# spec-pr

Criteria:

- [issue-lifecycle#acceptance-spec-pr](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr)
- [prototyping#acceptance-spec-pr-artifacts](../../../../docs/specs/prototyping.spec.html#acceptance-spec-pr-artifacts)
- [prototyping#acceptance-merge-mode](../../../../docs/specs/prototyping.spec.html#acceptance-merge-mode)
- [issue-lifecycle#acceptance-spec-pr-page-accepted](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-page-accepted)
- [issue-lifecycle#acceptance-spec-pr-other-commit](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr-other-commit)

Drive criterion: `issue-lifecycle#acceptance-spec-pr`
Drive criterion: `prototyping#acceptance-spec-pr-artifacts`
Drive criterion: `prototyping#acceptance-merge-mode`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-page-accepted`
Drive criterion: `issue-lifecycle#acceptance-spec-pr-other-commit`

The rules the command applies (its steps, refusals, body lines): `octo-feather-spec-pr --help`. Which Accept counts, and the merge mode a prototype candidate needs: `octo-feather-accepted` usage (`--slug`, Merge mode).

## Sub-features

- `branch-refused` a branch not named `spec/<slug>` refused, naming the fix.
- `main-conflict` origin's main moved to a change git cannot merge alone: refused naming the files, nothing merged.
- `new-spec` a new spec whose main moved after its Accept, replayed from the realcase demo (0xTomDaniel/octo-feather-realcase PR #73, re-recorded for #1487: main held no gh275-demo spec): the overlap with #44 printed, main merged, the status commit, the PR opened, the CI read.
- `rerun` the new-spec run again: nothing changes, no gh write.
- `revision` an accepted revision of that spec whose status is on main (PR #58): main merged, added and reworded criteria printed, kept rows as on main, the PR's body updated.
- `status-push` #58 on base gh275-ci (the kit's scope job), its branch at its merge of main: the status-only push, its run still running.
- `skipped-reopen` its rerun: the check job skipped on that run, #58 closed and reopened once, the new run read.
- `prototype` a spec accepted at a prototype candidate after a second freeze (realcase PR #81, spec/gh1459-demo, based on gh1459-proto-base at main-before; #1461): the strip step's removing commit between the accepted commit and the status commit, the PR's files only the spec and its status file.
- `merge-mode` the same candidate in a repository that does not allow merge commits (#1464): the kickoff check refuses naming GitHub's "Allow merge commits", and the spec PR stops at its accepted step, nothing pushed.
- `pages-accepted` Spec Chat #25's shape (0xTomDaniel/spec-chat#25, #1613): 19 pages accepted at one commit, mockups one commit later, then a test fix and a skill hold, published (realcase PR #90 replayed): each page checked against its own acceptance, each status file naming its own accepted commit, no review row registered again.
- `other-commit-refused` the same shape plus a commit moving mockups off its accepted text: refused before any push, the fix it prints restoring that text.
- `other-commit` the branch without that edit, published: the spec PR's body names each later commit no page owns with the files it changes.
- `prior-counts` a spec on main with no status file there, one criterion reworded and one added: `--dry-run` prints the body counting new planned, changed planned and prior apart.

## How to get to it (user POV)

- The director, at the Spec PR step (`agents/director.md`), in the worktree of the shaping branch `spec/<slug>`: `octo-feather-spec-pr [SPEC...] --notes notes.md` (notes: the shaper's build notes, put in the body verbatim). `--dry-run` stops before the push and prints the body.
- Each step prints `<step>: ok ...` or `<step>: refused: <why>; fix: <what>`; the fix is done by hand, then the same command rerun.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/spec-pr/`; each case's gh calls as `<case>.obs.gh-calls`, its first-parent commits after the accepted one as `<case>.obs.after` (sha, parents, subject).

Offline: the testkit's gh (`tests/gate/kit/testkit/gh.py`) first on PATH answers only real gh's recordings (`tests/gate/kit/testkit/recordings/spec-pr-realcase.json`, `spec-pr-revision.json`, `spec-pr-status-push.json`, `spec-pr-prototype.json`, `merge-mode-allowed.json`, `merge-mode-forbidden.json`, `spec-pr-live-loop.json` and `spec-pr-no-workflows.json`; the scratch cases get only their open PR list reads); git's origin is a scratch bare repo holding every ref of `spec-pr-realcase.bundle` (refs/pull/N/head as GitHub served them), its main set to the one each demo found; the owner's Accept is a registry row and the review page's hand-off in a scratch `XDG_STATE_HOME`, as the demo's.

- **Branch refused** (`branch-refused`). A scratch target on branch `a-flow`, its spec accepted: observe exit 1, the last line `branch: refused: branch a-flow is not named spec/<slug>; fix: ...`, no gh call.
- **Main conflict** (`main-conflict`). The same target renamed `spec/a-flow`, origin's main moved to another edit of the spec's criterion line: observe exit 1, `main: refused: ... conflicts in docs/specs/a.spec.html`, HEAD the accepted commit, no merge in progress.
- **Prior counts** (`prior-counts`). A scratch target whose main holds `b.spec.html` (three criteria), no status file; `spec/prior` rewords one and adds one, accepted: `octo-feather-spec-pr --dry-run` exits 0, the body's `Criteria: b: 1 new and 1 changed planned (acceptance-four, acceptance-two); 2 prior; ...`, the status commit `... 1 new and 1 changed planned, 2 prior`, the unchanged rows prior.
- **Pages accepted at two commits** (`pages-accepted`). A world built by the kit's fixture `tests/fixtures/spec-pr/build_live_loop.py` (its docstring: 19 pages accepted at A, mockups at A+1, a test fix and a skill hold after; fixed identity and dates, origin's default branch `live-loop-base`), the testkit's gh replaying `spec-pr-live-loop.json` (the command run for real on the realcase, PR #90; `evidence/gh1612-pages/record-live-loop-pr`) with its ci step answered by `spec-pr-no-workflows.json`: `octo-feather-spec-pr --notes notes.md` exits 0; the pr line `pr: ok #90 ... (opened; open, ready, head <short>, body as written)`, origin's spec/live-loop the recorded head; one gh write, `pr create --base live-loop-base --head spec/live-loop`; each `pNN.status.json` names A, `mockups.status.json` A+1; the status commit `spec status: live-loop accepted at <A>, <A+1>, 21 new criteria planned`; the sent body's 20 `Spec acceptance:` lines, 19 at A and mockups at A+1; registry.toml byte for byte as built.
- **Other commit refused** (`other-commit-refused`). A fresh world from the same fixture plus a commit editing mockups after its Accept: exit 1, the last line `spec: refused: docs/specs/mockups.spec.html in HEAD differs from its accepted commit <A+1>; fix: restore its accepted text (git checkout <A+1> -- docs/specs/mockups.spec.html, then commit it)...`, HEAD unmoved, nothing pushed; that checkout gives mockups its accepted bytes back.
- **Other commit** (`other-commit`). The branch reset past that edit, published as `pages-accepted` is: exit 0, PR #90 opened at the recorded head, mockups at HEAD as at A+1, and the sent body's `Commit <commit> after the acceptance at <A+1>, no page's own, changes <files>; every page stays as accepted.` lines, oldest first: the test fix (tests/test_directions.sh), the skill hold (skills/live-loop/SKILL.md).
- **New spec** (`new-spec`). `octo-feather-spec-pr docs/specs/gh275-demo.spec.html --notes notes.md` on `spec/gh275-demo`: observe exit 0, the first line `overlap: ok #44 gh275-other conflicts in ...`, the last `next: name the PR's supervisor: octo-feather-start --spec-pr 73 --cwd <the worktree>` (every demo run below ends so, its PR's number); the first-parent commits after the accepted one the demo's status commit over a merge of the main origin held, the spec unchanged; one gh write, `pr create --head spec/gh275-demo` citing the accepted commit; no `issue` call.
- **Rerun** (`rerun`). `new-spec` again, the same tape and call log: exit 0, HEAD unchanged, no gh write.
- **Revision** (`revision`). `octo-feather-spec-pr --notes notes.md` on `spec/gh275-demo-rev`: exit 0, the same commit shape, the status line naming `criterion text changed acceptance-greet-name; 2 kept unchanged`, the status commit `... 1 new and 1 changed planned`, one gh write, `pr edit` (the body updated).
- **Status push** (`status-push`). From the branch's merge of main: exit 0, no gh write, the ci line `ci: ok check (pull_request) running ...`, then the next line.
- **Skipped, reopened** (`skipped-reopen`). Its rerun: writes `pr close`, `pr reopen`, and the line `ci: ok #58 closed and reopened: job check skipped on check ...`.
- **Prototype** (`prototype`). `octo-feather-spec-pr --notes notes.md` on `spec/gh1459-demo` at the accepted candidate (origin from `prototype-realcase.bundle`, its main the tag `main-before`; tape `spec-pr-prototype.json`, the demo's rerun reads): observe exit 0, HEAD the tag `published`, a `strip: ok <short> removes candidate <short>'s change (...)` line after `spec`, the first-parent commits after the candidate the removing commit (its shape: `octo-feather-spec-pr --help`, strip) then the status commit, `git diff --name-only <main>...HEAD` only the spec and its status file, no gh write; tape `spec-pr-prototype.json` plus realcase's merge commit setting, allowed (`merge-mode-allowed.json`).
- **Merge mode** (`merge-mode-accepted`, `merge-mode`). The prototype world again, fresh, gh answering the setting's read as recorded in a clone of a public project with merge commits off (`merge-mode-forbidden.json`, a recording answering `{"mergeCommitAllowed":false}`). `octo-feather-accepted docs/specs/gh1459-demo.spec.html --slug gh1459-demo`: observe exit 1, `kickoff refused: ...` naming GitHub's "Allow merge commits". Then `octo-feather-spec-pr --notes notes.md`: exit 1, the last line `accepted: refused: kickoff refused: ...` naming the setting; HEAD and origin's `spec/gh1459-demo` the candidate (nothing committed or pushed); gh calls only the open PR list and the setting's read.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The acceptance is the review row of the branch's slug, not the newest Accept of the spec path: one path can have several rows (a revision shaped beside the first).
- The CI read waits in 10 s steps until a run shows on the head: each realcase replay waits one step, as the demo did.
- The replays rebuild the demos' merge and status commits byte for byte only with the demo's commit identity and dates (each published tag's), which the drive sets; another date gives another head, and the recorded `run list --commit` no longer matches.
- SPEC defaults to the specs the branch changes against main's merge base; a spec whose accepted commit main already holds (the realcase's, after #73) needs SPEC named, as the new-spec case does.
- GitHub shows a PR's new head some seconds after a push: the pr step reads it again in 10 s steps (the status-push demo waited one).
- The still-skipped refusal (the check job skipped again after the reopen) has no case: the scope job leaves its output empty on a reopened run, so the realcase cannot give one.
