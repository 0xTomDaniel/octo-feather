# gh1422: merge-ask fails on a criterion this lane made stale with no result

Ticket #1422 (lane gh1410), quality #qc-reprove, #acceptance-reprove-missing.

Smoke: .agents/skills/verify-octo-feather/features/merge-ask-proof.md .agents/skills/verify-octo-feather/features/README.md .agents/skills/verify-octo-feather/scripts/verify-octo-feather (the drive the feature file names, run as `.agents/skills/verify-octo-feather/scripts/verify-octo-feather run merge-ask-proof` at 658e701e plus the test file's lint fixes, after the merge with gh1410's tip 588dabf2), offline: a scratch target, the kit's offline gh over a scratch snapshot. All 7 cases PASS, the new reprove-missing (refuses, one item, `made stale: demo#acceptance-b (changed by this lane: g2): no qc result at the judged head <head12>`) and reprove-proved (passes, `Proved again (...)` listing it with g2 and its qc report) among them. Evidence records 20261203T053629Z-241c3ccf, 20261203T053630Z-cb1d83fd, 20261203T053630Z-0a89234a.

The demo, on the recorded real case (tests/gate/kit/merge_ask_reprove.py: kit PR #1372 at its merged head f9fe4bca, base 67fc426d, its gh answers recorded with testkit/capture.py): `octo-feather-lane merge-ask 1372 --status docs/specs/quality.status.json` exits 1, 7 items, each `made stale: <cid> (changed by this lane: scripts/octo-feather-spec-status): no qc result at the judged head f9fe4bca5624`, the 7 criteria PR #1372's own body names as made stale by that change.

Not run: the drive inside the qc sandbox by hand (`scripts/octo-feather-qc-sandbox -- ... run merge-ask-proof`) fails brownfield-full-1 and every case after it with `justfile does not parse: mise ERROR No version is set for shim: just` in octo-feather-integrate, the same at gh1410 588dabf2 without this change.
