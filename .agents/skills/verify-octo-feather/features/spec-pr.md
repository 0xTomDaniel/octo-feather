# spec-pr

Criteria:

- [issue-lifecycle#acceptance-spec-pr](../../../../docs/specs/issue-lifecycle.spec.html#acceptance-spec-pr)

Drive criterion: `issue-lifecycle#acceptance-spec-pr`

The rules the command applies (its steps, refusals, body lines): `octo-feather-spec-pr --help`. Which Accept counts: `octo-feather-accepted` usage (`--slug`).

## Sub-features

- `branch-refused` a branch not named `spec/<slug>` refused, naming the fix.
- `main-conflict` origin's main moved to a change git cannot merge alone: refused naming the files, nothing merged.
- `new-spec` a new spec whose main moved after its Accept, replayed from the realcase demo (0xTomDaniel/octo-feather-realcase PR #57): main merged, the status commit, the PR opened, the CI read.
- `rerun` the new-spec run again: nothing changes, no gh write.
- `revision` an accepted revision of that spec whose status is on main (PR #58): main merged, added and reworded criteria printed, kept rows as on main.

## How to get to it (user POV)

- The director, at the Spec PR step (`agents/director.md`), in the worktree of the shaping branch `spec/<slug>`: `octo-feather-spec-pr [SPEC...] --notes notes.md` (notes: the shaper's build notes, put in the body verbatim). `--dry-run` stops before the push and prints the body.
- Each step prints `<step>: ok ...` or `<step>: refused: <why>; fix: <what>`; the fix is done by hand, then the same command rerun.

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/spec-pr/`; each case's gh calls as `<case>.obs.gh-calls`, its first-parent commits after the accepted one as `<case>.obs.after` (sha, parents, subject).

Offline: the testkit's gh (`tests/gate/kit/testkit/gh.py`) first on PATH answers only real gh's recordings (`tests/gate/kit/testkit/recordings/spec-pr-realcase.json`, `spec-pr-revision.json`); git's origin is a scratch bare clone of `spec-pr-realcase.bundle`, its main set to the one each demo found; the owner's Accept is a registry row and the review page's hand-off in a scratch `XDG_STATE_HOME`, as the demo's.

- **Branch refused** (`branch-refused`). A scratch target on branch `a-flow`, its spec accepted: observe exit 1, the last line `branch: refused: branch a-flow is not named spec/<slug>; fix: ...`.
- **Main conflict** (`main-conflict`). The same target renamed `spec/a-flow`, origin's main moved to another edit of the spec's criterion line: observe exit 1, `main: refused: ... conflicts in docs/specs/a.spec.html`, HEAD the accepted commit, no merge in progress.
- **New spec** (`new-spec`). `octo-feather-spec-pr --notes notes.md` on `spec/gh275-demo`: observe exit 0, every step ok; the first-parent commits after the accepted one the status commit and a merge of the main origin held; the `pr create` call `--head spec/gh275-demo`, its body citing the acceptance id and commit; no gh call writing an issue.
- **Rerun** (`rerun`). `new-spec` again, the same tape and its call log kept (each call replays its second recording): exit 0, HEAD unchanged, no gh write.
- **Revision** (`revision`). The same on `spec/gh275-demo-rev`: observe exit 0, the same commit shape over the main origin held, and the status line naming `added acceptance-greet-json` and `criterion text changed acceptance-greet-name`.
- **Side effects.** Every cwd stays empty and the kit's `git status` unchanged.

## Gotchas

- The acceptance is the review row of the branch's slug, not the newest Accept of the spec path: one path can have several rows (a revision shaped beside the first).
- The CI read waits in 10 s steps until a run shows on the head: each realcase replay waits one step, as the demo did.
- The replays rebuild the demos' merge and status commits byte for byte only with the demo's commit identity and dates (each published tag's), which the drive sets; another date gives another head, and the recorded `run list --commit` no longer matches.
