# gh1459: the spec-pr prototype demo re-recorded after main's #1506 (prior_at)

Why: #1506 (gh1460) makes `octo-feather-spec-status init` write `prior_at` when the spec's dir is on the default
branch, and changes the spec PR body's Criteria line. The lane's prototype demo (realcase spec PR #62, head
1435b7d4) no longer replays: on main-before the command now makes status commit 40705c88 (its file holds
`"prior_at": "54b473e4..."`), whose PR view the tape lacked.

What replays unchanged (each run by name after the merge): test_prototype_promote.py (15), test_merge_mode.py (3),
test_lane_start.py (13), test_qa_grading.py (24), and the rest of test_spec_pr.py. Their recordings and bundles are
byte-for-byte as before, except prototype-realcase.bundle's two tags below.

Re-recorded, on 0xTomDaniel/octo-feather-realcase:
- Head: `octo-feather-spec-pr --dry-run --notes notes.md` at this kit on the bundle's main-before (54b473e4), the
  demo's identity and dates (the old tag published's), as tests/gate/kit/spec_pr.py `prototype` replays it: 40705c88.
- Branch gh1459-proto-base pushed at main-before; spec/gh1459-demo force-pushed to 40705c88; PR #81 opened by hand
  (`gh pr create --base gh1459-proto-base`, the body the dry run printed); its check passed (run 47729031108).
- Tape: `capture.py spec-pr-prototype` (scenario updated: PR 81, head 40705c88, run 47729031108).
- PR #81 merged with a merge commit into gh1459-proto-base (b02d7405, parents 54b473e4 and 40705c88); realcase main
  untouched. prototype-realcase.bundle rebuilt with the same refs: tags published (40705c88) and merged (b02d7405)
  moved; main bbd04a71, main-before, accepted, promoted unchanged.
