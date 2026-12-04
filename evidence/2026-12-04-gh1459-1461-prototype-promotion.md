# gh1459 #1461: spec PR strip and lane promotion, live on the realcase

Rule: prototyping #to-main-strip, #to-main-promote; issue-lifecycle #lanes-promotion; docs/adr/0032.

## Live runs (0xTomDaniel/octo-feather-realcase)

- spec/gh1459-demo built with plain git by `octo-feather-prototype --help`'s layout (tests/gate/kit/testkit/prototype.py): seed, candidate 1 (02cb65d8), a spec edit, withdrawal W (8c3dd028), candidate 2 (50429368), accepted there (Spec Chat Accept fixture in a scratch XDG_STATE_HOME).
- `octo-feather-spec-pr --notes notes.md`: every step ok, `strip: ok 2b3ff66bafec removes candidate 50429368a030's change (2 files; committed; ...)`, PR #62 opened; its rerun: check passed, no write. gh's PR files: docs/specs/gh1459-demo.spec.html, docs/specs/gh1459-demo.status.json only.
- `gh pr merge 62 --merge --match-head-commit 1435b7d4`: merge d5be7e65; main's tree has no realcase/app file. #64 then moved README.md on main (bbd04a71).
- Fresh clone, `git switch -c gh1459-promote-demo origin/main`, `scripts/octo-feather-lane promote gh1459-demo`: `promote: ok 4d59722414db... Promote prototype gh1459-demo onto main bbd04a71d95e (candidate 50429368a030, removed by 2b3ff66bafec)`; diff to main: A realcase/app/greet.py, A realcase/app/test_greet.sh (notes.txt, candidate 1's only, absent). Rerun: same commit, `already`. Draft PR #65 lists it as its first commit.

Smoke: agents/supervisor.md wording only (its Never list says "promote a release"); `just check-roles` passes on it. No supervisor run: this records the command, not a supervisor following its instructions (owed: docs/owed-evals/1461.md).
Smoke: .agents/skills/implement-spec/SKILL.md .skillfile/patches/skills/implement-spec/ step 4's prototype promotion: the command it names, `octo-feather-lane promote gh1459-demo`, run on a lane branch from main as above (live and `verify-octo-feather drive lane-promote`); `check-vendored` passes on pin plus patch. No supervisor run (owed eval).
Smoke: agents/director.md wording only ("a release's promotion"); `just check-roles` passes on it.
Smoke: .agents/skills/verify-octo-feather/features/ spec-pr.md (prototype) and lane-promote.md cases run as the live runs above and as tests/gate/kit/spec_pr.py prototype, prototype_promote.py promote_realcase, promote_refused (all pass); README.md lists lane-promote.
Removed: the supervisor.md Pilot-first sentence naming promote (review gh1459, prose-duty: its when and how moved to implement-spec step 4); the bare word "promote" in the supervisor's Never list and the director's acceptance lines (release sense), which collided with `octo-feather-lane promote`.

## Verify drives

- `verify-octo-feather drive lane-promote`: realcase, rerun, own-commit, not-found PASS.
- `verify-octo-feather drive spec-pr`: the seven earlier cases and prototype PASS.
