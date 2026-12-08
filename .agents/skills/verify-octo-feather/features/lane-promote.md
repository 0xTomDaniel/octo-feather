# lane-promote

Criteria:

- [prototyping#acceptance-promotion](../../../../docs/specs/prototyping.spec.html#acceptance-promotion)
- [prototyping#acceptance-promotion-conflict](../../../../docs/specs/prototyping.spec.html#acceptance-promotion-conflict)
- [prototyping#acceptance-disposable-no-promotion](../../../../docs/specs/prototyping.spec.html#acceptance-disposable-no-promotion) (the `not-found` case's refusal; its realcase proof, spec PR #66 shaped with a throwaway prototype: tests/gate/kit/test_prototype_promote.py::test_promote_throwaway)
- [prototyping#acceptance-promotion-stopped](../../../../docs/specs/prototyping.spec.html#acceptance-promotion-stopped) (the recovery contract, prototyping #to-main-promote-recovery: the `stray` case drives its refusal; its kill and rerun proofs are its tagged tests in tests/gate/kit/test_prototype_promote.py, not driven here; the `help` case shows the contract `promote --help` states)

Drive criterion: `prototyping#acceptance-promotion`
Drive criterion: `prototyping#acceptance-promotion-conflict`

The rules the command applies (what it finds, what it commits, its refusals): `octo-feather-lane --help`, promote. The spec PR's removing commit it undoes: `octo-feather-spec-pr --help`, strip.

## Sub-features

- `stray` the lane's own file at a path the prototype adds: refused naming it, HEAD, index and worktree byte-for-byte unchanged.
- `realcase` the realcase demo (0xTomDaniel/octo-feather-realcase): spec PR #62 merged with a merge commit, main moved by #64 (README.md only), a fresh clone's lane branch from main; the promotion commit is draft PR #65's first commit; the prototype accepted after a second freeze, so only the newest candidate's change comes back.
- `rerun` the same command again on that branch: it prints the same commit, nothing changed.
- `not-found` a main with no removing commit for the slug (a spec shaped with a spike or a throwaway prototype, or a spec PR not merged with a merge commit): refused, saying a spike and a throwaway prototype have no promotion, the branch unchanged.
- `own-commit` a lane branch with a commit of its own past main: refused, the branch unchanged.
- `help` `octo-feather-lane promote --help`: promote's own entry of `octo-feather-lane --help`, the recovery contract it states (prototyping #to-main-promote-recovery) with no restore command, nothing read or made.
- `conflict` the realcase conflict demo (#1462): spec PR #67 of spec/gh1459-conflict merged with a merge commit, then main moved by #68 in both files its prototype changed (README.md, realcase/gh1459-conflict.txt), #69 a cleanup; a fresh clone's lane branch from main: refused naming both files, HEAD, index and worktree byte-for-byte unchanged.

## How to get to it (user POV)

- The supervisor, first step of the pilot of the lane that owns an accepted evolutionary prototype (the `implement-spec` skill, step 4, Pilot first), in the lane's checkout on its branch made from origin's default branch: `octo-feather-lane promote <slug>`, `<slug>` the spec branch's (`spec/<slug>`).
- It prints `promote: ok <commit> Promote prototype <slug> onto main <short> (candidate <short>, removed by <short>)` (`(resumed: a run killed partway)` when it finished a stopped one), or `octo-feather-lane promote: <why>; fix: ...`, exit 1; on a conflict `octo-feather-lane promote: promoting <slug> conflicts in <file>, <file>; <branch> unchanged`, exit 1.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive lane-promote`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/lane-promote/`; each case's HEAD as `<case>.obs.head`, the realcase's diff to main as `realcase.obs.diff` and draft PR #65's recorded first commit as `realcase.obs.draft-first`.

Offline: git's origin is a scratch bare repo holding every ref of `tests/gate/kit/testkit/recordings/prototype-realcase.bundle` (main after #64; tags `accepted`, `promoted`); the lane is a fresh `git clone` of it on `git switch -c gh1459-promote-demo origin/main`, with the commit identity and date of the tag `promoted`. No gh call: the draft PR's commits are read from `lane-promote-realcase.json`.

- **Stray** (`stray`). In that lane, before the realcase case, a file of its own at `realcase/app/greet.py` (a path the prototype adds): `octo-feather-lane promote gh1459-demo`: exit 1, `the lane checkout is not clean, untracked or ignored at a path the promotion touches: realcase/app/greet.py; nothing written`; observe `stray.obs.state` (HEAD, and sha256 of .git/index and of every worktree file) the same before and after. The file is then removed.
- **Realcase** (`realcase`). `octo-feather-lane promote gh1459-demo`: observe exit 0, `promote: ok <sha> ...`, `<sha>` HEAD, the tag `promoted`, and the first commit `pr view 65 --json ...commits` recorded; `git diff --name-status origin/main HEAD` exactly `A realcase/app/greet.py`, `A realcase/app/test_greet.sh`; no `realcase/app/notes.txt`.
- **Rerun** (`rerun`). The same command: exit 0, `(already gh1459-promote-demo's first commit)`, HEAD unchanged.
- **Not found** (`not-found`). A scratch origin whose main holds a candidate merged as is (a merge commit with `Prototype-Candidate: p`, no removing commit), on lane branch `lane` from it: exit 1, `no commit in origin/main's history removes a prototype candidate of <slug> (trailer Prototype-Removed): a spike and a throwaway prototype have no promotion, ...`.
- **Own commit** (`own-commit`). A branch `own` from the realcase's origin/main with one commit of its own: exit 1, `the promotion is the lane branch's first commit`, HEAD unchanged.
- **Conflict** (`conflict`). A second scratch origin holding the same bundle's refs, then `prototype-conflict-realcase.bundle`'s (main after #69; tags `conflict-accepted`, `conflict-merged`, `conflict-advanced`), a fresh clone on `git switch -c gh1459-conflict-lane origin/main`: `octo-feather-lane promote gh1459-conflict`: exit 1, `promoting gh1459-conflict conflicts in README.md, realcase/gh1459-conflict.txt; gh1459-conflict-lane unchanged`; observe `conflict.obs.state` (HEAD, and sha256 of .git/index and of every worktree file) the same before and after.
- **Help** (`help`). From the case's empty cwd (no git repository): `octo-feather-lane promote --help`: exit 0, stderr empty, stdout starting `  octo-feather-lane promote SLUG   the lane's first commit`, holding the line `  octo-feather-lane promote -h|--help this entry alone, nothing read or made`, `prototyping #to-main-promote-recovery`, `It runs only in a clean lane checkout`, `(resumed: a run killed partway)` and `No copy is kept and there is no restore`, and no `--restore`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The promotion commit is the demo's to the byte only with the demo's identity and date (the tag `promoted`'s); another date gives another commit, and the draft PR's recorded first commit no longer matches.
- The removing commit is found in origin's default branch's history, so the spec PR must merge with a merge commit; a squash or rebase merge leaves nothing to find (prototyping #to-main-strip).
- The demo's PR #65 is a draft never merged: realcase main keeps none of the prototype's code.
- Which conflicts it names (textual only), what a checkout must be clean of and how a rerun finishes a stopped promotion: `octo-feather-lane --help`, promote. The rename, deletion, manifest and lockfile case and the stopped ones are proved by tests/gate/kit/prototype_promote.py promote_whole, promote_stopped, promote_unclean (each refusal of a checkout not clean) and promote_killed (killed before the move, mid-checkout, before the ref and after the move, each rerun finishing it), not driven here.
