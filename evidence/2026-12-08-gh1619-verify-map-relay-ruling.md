# gh1619: the merge-tiers verify map links the relay carry and ruling criteria

Change: .agents/skills/verify-octo-feather/features/merge-tiers.md links issue-lifecycle#acceptance-merge-guard-resolution-carry, -resolution-refused, -repin, -lane-merge (#1607) and acceptance-ruling-posted, -post-refused (#1619), and gives their tagged tests' scenarios as the recipe (no drive case: the feature entry contract asks a case only for a Drive criterion line, and those are unchanged); features/README.md's merge-tiers line names them. No role file, drive or helper changes.

Smoke: .agents/skills/verify-octo-feather/features/merge-tiers.md (the relay carry and ruling sub-features, their tapes, clock and gotchas; each scenario below run as the map says)
Smoke: .agents/skills/verify-octo-feather/features/README.md (the merge-tiers line; the map's doctor below)

## The map's recipe run at head 699c27aa

From the kit checkout, as the map's Sub-features give each command:

- `python3 tests/gate/kit/lane_relay_carry.py resolution_carry`, `resolution_refused`, `repin`, `lane_merge`: each exit 0, `<scenario>: ok` (relay-carry-1607.json replayed tape-only, PR #84's commits rebuilt).
- `python3 tests/gate/kit/lane_ruling_post.py ruling_posted`, `ruling_post_refused`: each exit 0, `<scenario>: ok` (lane-ruling-1619.json replayed tape-only, the clock at 2026-12-08T06:18:00Z): the posted links issuecomment-7508042633 and -7508047673 printed alone on stdout; the foreign and unknown heads and the supervisor's pane refused, no comment.
- `verify-octo-feather launch`, `doctor` (exit 0), `cleanup` on this checkout, scratch run and evidence dirs.
- `just check-refs`, `check-dashes`, `check-skills`, `check-home-paths`, `check-vendored`: ok.

Testkit gh first on PATH answering only the recordings; scratch HOME and state; no live Herdr, GitHub or model route.
