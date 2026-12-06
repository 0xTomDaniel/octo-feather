# merge-digest

Worked examples of `octo-feather-lane digest`'s text for 2026-11-28 on the realcase's recorded merges (tests/gate/kit/lane_digest.py; the verify skill's merge-tiers drive), each file the text above the `sha256` line, plus one final newline, and its sha256 (`sha256sum` of the text without that newline):

- `2026-11-28-day.txt`: #51 and #52 merged through `merge` (tier 1, tier 2 in full), #53 outside it; then the prior block (issue 1491), the realcase's default branch as recorded after its PR #78 (tests/gate/kit/testkit/recordings/realcase-prior-1491.json): 6 status files, gh1491-prior-a with 2 prior criteria and gh1491-prior-b with 1. sha256 3039b39f56ea605dae2c37e0c60a67f75be4b9dbd710eadb1869528b5ce4ec1a.
- `2026-11-28-due.txt`: only #51 merged through `merge`; #52 and #53 `tier not recorded`. sha256 c2f4aa808dc49b1d6c212b0e0c7a2d424c06032476441519a2e7b7fc9bdc55b1.
