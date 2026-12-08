# gh1613: verify-octo-feather spec-pr drives pages accepted at different commits

Change: the spec-pr feature map (`.agents/skills/verify-octo-feather/features/spec-pr.md`) gains the criteria
issue-lifecycle#acceptance-spec-pr-page-accepted and #acceptance-spec-pr-other-commit, their Drive criterion lines and
three cases, `pages-accepted`, `other-commit-refused` and `other-commit`; the drive builds each world with the kit's one
live-loop fixture, `tests/fixtures/spec-pr/build_live_loop.py` (Spec Chat #25's shape: 19 pages accepted at A, mockups at
A+1, a test fix and a skill hold after). The command's rule: `scripts/octo-feather-spec-pr --help`, spec.

Smoke: .agents/skills/verify-octo-feather/features/spec-pr.md (the recipe the drive below follows; no model run)

## The drive

`.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive spec-pr` on gh1612-1613 (a24589dd plus the
fixture's rename to build_live_loop.py, committed after): PASS, 14 cases, the 11 earlier ones unchanged. The new ones:

- `pages-accepted`: exit 0; p01..p19.status.json name A, mockups.status.json A+1; subject `spec status: live-loop
  accepted at <A>, <A+1>, 21 new criteria planned`; 20 `Spec acceptance:` lines, 19 at A, mockups at A+1; registry.toml's
  SHA-256 as built; the only gh call the open PR list.
- `other-commit-refused`: a commit editing mockups after its Accept; exit 1, `spec: refused: docs/specs/mockups.spec.html
  in HEAD differs from its accepted commit <A+1>; fix: restore its accepted text (git checkout <A+1> -- ..., then commit
  it)...`, HEAD unmoved.
- `other-commit`: that fix followed; exit 0, mockups as at A+1, the body naming the test fix (tests/test_directions.sh),
  the skill hold (skills/live-loop/SKILL.md), the edit and the restore (the mockups page), oldest first.

## Rework: the cases publish (review of fcc31ee8, acceptance-test-gap)

The three cases now run the command without `--dry-run`: `pages-accepted` and `other-commit` publish the live-loop
branch against the recorded realcase PR #90 (`tests/gate/kit/testkit/recordings/spec-pr-live-loop.json`, recorded by
`evidence/gh1612-pages/record-live-loop-pr`; the ci step answered by `spec-pr-no-workflows.json`) and check the pr line,
origin's `spec/live-loop` at the recorded head, the one gh write `pr create --base live-loop-base --head
spec/live-loop` and the body it sent; `other-commit-refused` refuses before any push. Drive on gh1612-1613 before the
rework commit: PASS, 14 cases.
