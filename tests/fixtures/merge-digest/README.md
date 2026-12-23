# merge-digest

Worked examples of `octo-feather-lane digest`'s text for 2026-11-28 on the realcase's recorded merges (tests/gate/kit/lane_digest.py; the verify skill's merge-tiers drive), each file the text above the `sha256` line, plus one final newline, and its sha256 (`sha256sum` of the text without that newline):

- `2026-11-28-day.txt`: #51 and #52 merged through `merge` (tier 1, tier 2 in full), #53 outside it; then the prior block (issue 1491), the realcase's default branch as recorded after its PR #78 (tests/gate/kit/testkit/recordings/realcase-prior-1491.json): 6 status files, gh1491-prior-a with 2 prior criteria and gh1491-prior-b with 1; then the stale-by-model block (issue 1866), none there. sha256 7e59e8749075174aaae331a904ffedff7cc1ff380be869b3daed2221d27236b5.
- `2026-11-28-due.txt`: only #51 merged through `merge`; #52 and #53 `tier not recorded`. sha256 454a381b46abc5c02d6a84c571dbc48e88e1dc138d7eb240b68d6719a41185ad.
