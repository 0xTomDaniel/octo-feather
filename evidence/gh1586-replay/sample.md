# gh1586 sample replay: 80 blocking code-review findings (#1592)

Written by `python3 evidence/gh1586-replay/sample.py` (its docstring: population, draw, match, labels, later failures). The labels (sample.labels.json) are the reviewer's declaration replayed from the report's own words (ADR 0008 rung 3, class declaration), every from/planted/flow/severe/seen value backed by a verbatim quote the script found; each read by `scripts/octo-feather-lane fields` from sample/<lane>-<line>.md.

Rerun: `python3 evidence/gh1586-replay/sample.py` (reads the session state; `--refresh` reruns the correction issues' gh list). The population is frozen at the draw's time so the growing logs change nothing; that cut is the one thing beside the ticket's rule.

Match: a drawn line's report is the latest review report (a `(code-reviewer)` section of the lane's results folder) dated at or before the line whose text holds the line's class verbatim. Correction issues: `gh issue list --search "correction-lane in:title"` filtered to titles starting with the correction lanes' marker `[correction-lane <class>]` (scripts/correction_lanes.py MARK), kept in corrections.json.

- Population: 201 lines (frozen at 2026-12-08T12:00:00Z).
- Drawn: 80 (random.Random(1586).sample; the pairs below).
- Matched to a review report: 75; unmatched: 5 (listed below).
- Blocks: 76 Finding lines from the 75 matched lines (a log line summarizing several blocks of its report carries each); by kind: criterion 4, robustness 17, rule 54, test 1.
- Would-be notes: 7 of 76 blocks; by class: fail-open-violation 1, overstrict-schema 1, partial-promotion 1, unsafe-scratch-removal 1, unvalidated-codemod-input 1, unvalidated-edge 2.
- Severe (data-loss or security; blocks, never notes, told to the owner): 4.
- Recover asks (`fix: recover`; verdict refuses one with no seen link, #1590): 7.
- Later-failure matches: 0 (for 0 of 7 would-be notes).

## Later failures of each would-be note

A correction issue of the note's class filed after it (corrections.json), or a later blocking code-review finding of its class in any lane whose report shows it as kind test or linking a state seen for real (sample.labels.json `later`).

- gh1519.handoffs.jsonl:33 unvalidated-edge: none (later blocking lines of its class examined: gh1528.handoffs.jsonl:27 (robustness), gh1566.handoffs.jsonl:31 (rule), gh1596.handoffs.jsonl:20 (rule), gh1612.handoffs.jsonl:6 (rule), gh694.handoffs.jsonl:57 (rule))
- gh694.handoffs.jsonl:5 unsafe-scratch-removal: none (later blocking lines of its class examined: gh694.handoffs.jsonl:22 (robustness))
- gh1345.handoffs.jsonl:27 unvalidated-edge: none (later blocking lines of its class examined: gh1274.handoffs.jsonl:37 (rule), gh1274.handoffs.jsonl:50 (rule), gh1478.handoffs.jsonl:5 (rule), gh1478.handoffs.jsonl:17 (robustness), gh1478.handoffs.jsonl:25 (rule), gh1478.handoffs.jsonl:34 (rule), gh1519.handoffs.jsonl:33 (robustness), gh1528.handoffs.jsonl:14 (rule), gh1528.handoffs.jsonl:27 (robustness), gh1566.handoffs.jsonl:31 (rule), gh1596.handoffs.jsonl:20 (rule), gh1612.handoffs.jsonl:6 (rule), gh237.handoffs.jsonl:13 (rule), gh275.handoffs.jsonl:16 (rule), gh694.handoffs.jsonl:57 (rule))
- gh1274.handoffs.jsonl:10 unvalidated-codemod-input: none (later blocking lines of its class examined: none)
- gh1566.handoffs.jsonl:37 overstrict-schema: none (later blocking lines of its class examined: none)
- gh1345.handoffs.jsonl:8 fail-open-violation: none (later blocking lines of its class examined: gh1345.handoffs.jsonl:26 (robustness))
- gh1459.handoffs.jsonl:98 partial-promotion: none (later blocking lines of its class examined: none)

## Each block

| log line | report | class | kind | at | label |
|---|---|---|---|---|---|
| gh1457.handoffs.jsonl:6 | bf985a9f@2026-12-06T17:02:05Z | acceptance-test-gap | criterion | `tests/gate/kit/lane_kit_refresh.py:165` | block |
| gh1185.handoffs.jsonl:11 | 28c8b53c@2026-11-25T18:03:29Z | stash-guard-bypass | rule | `scripts/stash_guard.py:68` | block |
| gh1439.handoffs.jsonl:35 | 76b6354c@2026-12-04T08:23:53Z | prose-duty | rule | `agents/shaper.md:28` | block |
| gh1459.handoffs.jsonl:45 | 0f1fd6ed@2026-12-05T00:37:20Z | proxy-check | rule | `scripts/eval_grading.py:656` | block |
| gh1185.handoffs.jsonl:12 | 28c8b53c@2026-11-25T18:03:29Z | git-command-regression | robustness | `pi-role (its git stash guard)` | block (fix: recover, no seen link: verdict refuses it, B1) |
| gh1460.handoffs.jsonl:6 | 1f40e700@2026-12-05T19:18:11Z | unlisted-test-seam | rule | `evidence/gh1460-prior/replay.py:47` | block |
| gh1252.handoffs.jsonl:27 | eb53d22a@2026-11-25T04:12:46Z | scattered-test-support | rule | `tests/gate/kit/herdr_messaging.py:111` | block |
| gh1519.handoffs.jsonl:33 | a6a0bd06@2026-12-06T23:27:19Z | unvalidated-edge | robustness | `octo-feather-qc --covers HEAD HEAD` | would be note: state set by hand: a qc.toml with format = 999 and a sentinel setup, written by hand in a temporary repo; no public command produces its starting state |
| gh1596.handoffs.jsonl:57 | 2f5e1313@2026-12-08T08:12:21Z | prose-duty | rule | `.agents/skills/verify-octo-feather/features/scratch-roots.md:58` | block |
| gh1176.handoffs.jsonl:54 | bd1b4a21@2026-11-20T09:10:21Z | unlisted-test-seam | rule | `tests/gate/kit/cpu_budget.py:140` | block |
| gh1542.handoffs.jsonl:11 | 14d84d80@2026-12-07T02:48:49Z | reinvented-library | rule | `$(octo-feather-state)/lanes/archive/gh1542.results/3a140763-6d1a-40af-9f93-0b259a885bfd.md` | block |
| gh694.handoffs.jsonl:5 | cade71e6@2026-12-06T07:42:08Z | unsafe-scratch-removal | robustness | `octo-feather-scratch sweep` | would be note: state set by hand: SIGKILL of the wrapper and its Python by hand, leaving the sleep alive; no public command produces its starting state |
| gh1074.handoffs.jsonl:10 | 91a9dcff@2026-11-20T01:26:19Z | implementation-coupled-test | rule | `tests/gate/kit/herdr_close_log.py:100` | block |
| gh1542.handoffs.jsonl:5 | da7e3c93@2026-12-07T00:09:04Z | reinvented-library | rule | `both #1542 worker reports, Prior art: none` | block |
| gh1274.handoffs.jsonl:50 | 07b254db@2026-11-28T14:24:05Z | unvalidated-edge | rule | `evidence/gh1274-split/covers/launch.py:141` | block |
| gh994.handoffs.jsonl:63 | 1079f651@2026-11-20T00:16:31Z | misclassified-test-kind | rule | `tests/gate/kit/test_qc_gh.py` | block |
| gh1186.handoffs.jsonl:5 | 86abe922@2026-11-21T04:35:53Z | unlisted-test-seam | rule | `tests/gate/kit/fast_slot_free.py:120` | block |
| gh1234.handoffs.jsonl:118 | d354fd0b@2026-11-24T22:10:22Z | misclassified-test | rule | `tests/gate/kit/lane_post_merge_map.py:228` | block |
| gh644.handoffs.jsonl:34 | 041bbccd@2026-11-20T01:40:57Z | implementation-coupled-test | rule | `tests/gate/kit/lane_tickets.py:1206` | block |
| gh1586.handoffs.jsonl:38 | 2966f3d9@2026-12-08T07:04:15Z | duplicated-rule | rule | `.agents/skills/verify-octo-feather/features/review-precondition.md:15-18` | block |
| gh1255.handoffs.jsonl:90 | 67bf32bd@2026-11-25T06:50:45Z | proxy-check | rule | `.agents/skills/verify-octo-feather/scripts/verify-octo-feather:3239` | block |
| gh1186.handoffs.jsonl:26 | 3a5599c2@2026-11-21T10:09:03Z | unlisted-test-seam | rule | `tests/gate/kit/fast_slot_free.py:181` | block |
| gh1586.handoffs.jsonl:39 | 2966f3d9@2026-12-08T07:04:15Z | missing-behavior-smoke | rule | `.agents/skills/code-review/SKILL.md:76` | block |
| gh1234.handoffs.jsonl:23 | 908c9d8f@2026-11-23T22:53:06Z | duplicated-rule | rule | `docs/specs/quality.spec.html:126` | block |
| gh1141.handoffs.jsonl:22 | 6f4a2a22@2026-11-25T22:08:43Z | duplicated-mechanism | rule | `qc.toml:440` | block |
| gh694.handoffs.jsonl:22 | 08cde53d@2026-12-06T13:01:17Z | unsafe-scratch-removal | robustness | `octo-feather-scratch run` | block |
| gh1459.handoffs.jsonl:107 | 11d4d469@2026-12-06T18:08:53Z | backup-scope | robustness | `octo-feather-lane promote` | block, severe data-loss (fix: refuse) |
| gh237.handoffs.jsonl:13 | b7b4f944@2026-12-01T11:59:01Z | unvalidated-edge | rule | `tests/gate/kit/testkit/capture.py:175` | block |
| gh905.handoffs.jsonl:22 | 863a0faa@2026-11-20T05:38:12Z | prose-duty | rule | `agents/director.md:85` | block |
| gh1585.handoffs.jsonl:5 | 6025ee26@2026-12-08T04:43:56Z | tautological-test | rule | `tests/gate/kit/prototype_promote.py:595` | block |
| gh1566.handoffs.jsonl:31 | c7143682@2026-12-07T18:52:46Z | unvalidated-edge | rule | `justfile:724` | block |
| gh694.handoffs.jsonl:6 | cade71e6@2026-12-06T07:42:08Z | tautological-test | rule | `tests/gate/kit/gate_scratch.py:123` | block |
| gh1535.handoffs.jsonl:12 | 553f36b2@2026-12-08T01:58:36Z | non-public-demo | rule | `evidence/2026-12-07-gh1535-relay-carry-replay.py:29` | block |
| gh1141.handoffs.jsonl:21 | 6f4a2a22@2026-11-25T22:08:43Z | unvalidated-edge | rule | `.agents/skills/verify-octo-feather/scripts/verify-octo-feather:4145` | block |
| gh1519.handoffs.jsonl:11 | 55ed0f80@2026-12-06T17:18:19Z | target-setup-missing | robustness | `octo-feather-qc --covers HEAD` | block (fix: recover, no seen link: verdict refuses it, B1) |
| gh1224.handoffs.jsonl:25 | e72fce6d@2026-11-23T23:08:37Z | unvalidated-edge | rule | `scripts/merge_ask.py:3024` | block |
| gh694.handoffs.jsonl:23 | 08cde53d@2026-12-06T13:01:17Z | tautological-test | rule | `tests/gate/kit/scratch_need.py:117` | block |
| gh1345.handoffs.jsonl:27 | 27c3a3d0@2026-11-28T11:39:42Z | unvalidated-edge | robustness | `octo-feather-lane start` | would be note: state set by hand: the induced HTTP answer holding utilization: NaN; no public command produces its starting state |
| gh1566.handoffs.jsonl:52 | 5c8ed6a5@2026-12-08T02:31:11Z | test-kind | rule | `tests/gate/kit/test_scratch_blind.py:13` | block |
| gh1085.handoffs.jsonl:40 | b561546a@2026-11-20T02:26:45Z | unlisted-test-seam | rule | `tests/gate/kit/testkit/qa_box.py:769` | block |
| gh1274.handoffs.jsonl:10 | 1f634b9d@2026-11-28T05:40:43Z | unvalidated-codemod-input | robustness | `evidence/gh1274-split/split.py --tree` | would be note: state set by hand: either read added by hand to scratch copies of f7f16367; no public command produces its starting state |
| gh1075.handoffs.jsonl:107 | 62210cd3@2026-11-20T21:30:34Z | duplicated-rule | rule | `.agents/skills/herdr-comms/SKILL.md:163` | block |
| gh1274.handoffs.jsonl:36 | b251b055@2026-11-28T11:58:52Z | tautological-check | robustness | `evidence/gh1274-split/covers/covers.py check` | block |
| gh1492.handoffs.jsonl:26 | 52bd5f4e@2026-12-05T21:23:42Z | missing-fixture | test | `tests/gate/kit/lane_skipped_duplicate.py:55` | block |
| gh1176.handoffs.jsonl:11 | e9c5e9f7@2026-11-20T07:50:06Z | persistent-credential-copies | robustness | `scripts/octo-feather-qc-sandbox` | block, severe security (fix: refuse) |
| gh1566.handoffs.jsonl:37 | 72a9fbd1@2026-12-07T20:34:12Z | overstrict-schema | robustness | `just install-check` | would be note: state set by hand: GH_TOKEN set to an invalid token and GH_CONFIG_DIR=/nonexistent by hand; no public command produces its starting state (fix: recover, no seen link: verdict refuses it, B1) |
| gh1337.handoffs.jsonl:19 | dbbecb47@2026-11-28T09:10:33Z | duplicated-rule | rule | `.agents/skills/verify-octo-feather/features/merge-tiers.md:48` | block |
| gh905.handoffs.jsonl:4 | 450144cd@2026-11-20T03:37:18Z | invalid-serialization | robustness | `octo-feather-lane start` | block (fix: recover, no seen link: verdict refuses it, B1) |
| gh1141.handoffs.jsonl:10 | d6e53aae@2026-11-25T21:18:17Z | unvalidated-edge | rule | `.agents/skills/verify-octo-feather/scripts/verify-octo-feather:4072` | block |
| gh1450.handoffs.jsonl:5 | ca804e88@2026-12-04T15:08:13Z | overstrict-assertion | rule | `tests/gate/kit/user_mise_cleanup.py:68` | block |
| gh1255.handoffs.jsonl:11 | a3ad86f4@2026-11-24T22:19:30Z | fake-gh-store | rule | `tests/gate/kit/lane_merge_order.py:140` | block |
| gh1458.handoffs.jsonl:5 | ac4b6e83@2026-12-04T18:10:00Z | stale-feature-map | rule | `.agents/skills/verify-octo-feather/features/merge-tiers.md` | block |
| gh1345.handoffs.jsonl:8 | f5e8ade2@2026-11-28T08:24:54Z | fail-open-violation | robustness | `octo-feather-lane start` | would be note: state set by hand: the induced 401 answer and baseUrl=not-a-url, set by hand; no public command produces its starting state (fix: recover, no seen link: verdict refuses it, B1) |
| gh1596.handoffs.jsonl:58 | 2f5e1313@2026-12-08T08:12:21Z | tautological-test | rule | `tests/gate/kit/scratch_admission.py:133` | block |
| gh706.handoffs.jsonl:10 | f5e6119f@2026-11-20T10:51:27Z | duplicated-rule | rule | `.agents/skills/verify-octo-feather/features/README.md:55` | block |
| gh1234.handoffs.jsonl:21 | 908c9d8f@2026-11-23T22:53:06Z | inadequate-acceptance-test | criterion | `tests/gate/kit/test_hook_guards.py:17` | block |
| gh1527.handoffs.jsonl:83 | 96e85357@2026-12-08T06:53:27Z | adr-conflict | rule | `scripts/pi-role` | block |
| gh275.handoffs.jsonl:44 | 53b2e0c0@2026-12-01T07:16:38Z | unlisted-test-seam | rule | `evidence/2026-12-01-gh1307-spec-pr-replay.py:522` | block |
| gh1459.handoffs.jsonl:98 | 3782edb9@2026-12-06T15:07:57Z | partial-promotion | robustness | `octo-feather-lane promote --restore` | block, severe data-loss (fix: refuse) |
| gh1459.handoffs.jsonl:98 | 3782edb9@2026-12-06T15:07:57Z | partial-promotion | robustness | `octo-feather-lane promote --restore` | would be note: state set by hand: chmod add_f 0600 by hand after promotion; no public command produces its starting state |
| gh1459.handoffs.jsonl:89 | 3d2cf2a1@2026-12-06T13:28:31Z | partial-promotion | robustness | `octo-feather-lane promote` | block, severe data-loss (fix: recover) |
| gh1459.handoffs.jsonl:109 | 11d4d469@2026-12-06T18:08:53Z | shell-logic | rule | `.agents/skills/herdr-comms/assets/herdr-say:63` | block |
| gh1337.handoffs.jsonl:18 | dbbecb47@2026-11-28T09:10:33Z | unexercised-smoke | rule | `evidence/2026-11-28-gh1340-merge-digest-due.md:10` | block |
| gh1528.handoffs.jsonl:12 | 6465b3b6@2026-12-06T21:07:51Z | implementation-coupled-test | rule | `tests/gate/kit/lane_ci_wait.py:47` | block |
| gh1234.handoffs.jsonl:22 | 908c9d8f@2026-11-23T22:53:06Z | shell-policy-logic | rule | `.githooks/pre-commit:7` | block |
| gh1275.handoffs.jsonl:25 | e34bdc59@2026-11-26T11:01:07Z | implementation-coupled | rule | `tests/gate/kit/test_slot_queue.py:243` | block |
| gh275.handoffs.jsonl:26 | 7593b689@2026-12-01T03:15:45Z | criterion-not-demonstrated | criterion | `tests/gate/kit/test_spec_pr.py:16` | block |
| gh1234.handoffs.jsonl:137 | 3f3725db@2026-11-24T23:02:59Z | implementation-coupled-test | rule | `tests/gate/kit/lane_post_merge_map.py:119` | block |
| gh1186.handoffs.jsonl:6 | 86abe922@2026-11-21T04:35:53Z | test-adequacy | criterion | `tests/gate/kit/fast_slot_free.py:80` | block |
| gh1085.handoffs.jsonl:50 | 943883ee@2026-11-20T03:54:07Z | tautological-test | rule | `tests/gate/kit/test_qa_summary.py:76` | block |
| gh1185.handoffs.jsonl:22 | 9d6f8bb5@2026-11-25T18:28:00Z | git-command-regression | robustness | `pi-role (its git stash guard)` | block (fix: recover, no seen link: verdict refuses it, B1) |
| gh1085.handoffs.jsonl:29 | 032d3f9b@2026-11-20T00:51:59Z | script-loaded-test | rule | `tests/gate/kit/testkit/qa_box.py:561` | block |
| gh1478.handoffs.jsonl:18 | 5d0e91ae@2026-12-05T22:30:42Z | wrong-session-owner | rule | `scripts/octo-feather-prototype:1139` | block |
| gh1176.handoffs.jsonl:12 | e9c5e9f7@2026-11-20T07:50:06Z | test-kind-mismatch | rule | `tests/fast.sh:7` | block |
| gh1596.handoffs.jsonl:10 | 08466eac@2026-12-07T21:05:32Z | duplicated-rule | rule | `.agents/skills/herdr-comms/SKILL.md:113` | block |
| gh1586.handoffs.jsonl:51 | b6c415d0@2026-12-08T09:34:57Z | missing-behavior-smoke | rule | `evidence/2026-12-08-gh1590-seen-recover-smoke.md:66` | block |

## Unmatched (no review report of the lane, dated at or before the line, holds its class)

- gh1103.handoffs.jsonl:9 (2026-11-19T22:36:48Z, class layered-test-case): tests/check-dashes.sh:28 keeps the agents/x.md em dash case that tests/gate/kit/test_check_dashes.py:39 also runs in-process; give the command probe a distinct fixture
- gh1141.handoffs.jsonl:59 (2026-11-26T00:46:19Z, class review-range-off-chain): supervisor briefed the #1311 review from ba53fe1b (qc status commit) not 2205d977 (last reviewed head): verdict cannot post rounds 76f50dbd, eb86e27f, e80401e2; posting needs one delta round 2205d977..e80401e2
- gh1141.handoffs.jsonl:87 (2026-11-26T08:51:12Z, class non-main-merge-review): merge-ask: merging lane gh1255's branch (not main) keeps no review verdict; full fresh review of 5be56dc7 required (96 items)
- gh275.handoffs.jsonl:39 (2026-12-01T06:28:54Z, class multi-spec-order): (found by #1307 replay) octo-feather-spec-pr status step checks after each spec's init: #1270 replay (two specs, later adds criteria) refuses and leaves a modified file; #1307 replay; rework to implementer-1305
- gh1085.handoffs.jsonl:14 (2026-11-19T21:45:36Z, class interface-contract): eval_grading.py:1400-1402,1424,1435 grade(sandbox=None) raises AttributeError; #1087 defines None as no sandbox, ran/attempt_blocked failing 'the sandbox sent no whole attempt record'

## The draw

(gh1457.handoffs.jsonl, 6) (gh1185.handoffs.jsonl, 11) (gh1103.handoffs.jsonl, 9) (gh1439.handoffs.jsonl, 35) (gh1459.handoffs.jsonl, 45) (gh1185.handoffs.jsonl, 12) (gh1460.handoffs.jsonl, 6) (gh1252.handoffs.jsonl, 27) (gh1141.handoffs.jsonl, 59) (gh1519.handoffs.jsonl, 33) (gh1596.handoffs.jsonl, 57) (gh1176.handoffs.jsonl, 54) (gh1542.handoffs.jsonl, 11) (gh694.handoffs.jsonl, 5) (gh1074.handoffs.jsonl, 10) (gh1542.handoffs.jsonl, 5) (gh1274.handoffs.jsonl, 50) (gh994.handoffs.jsonl, 63) (gh1141.handoffs.jsonl, 87) (gh1186.handoffs.jsonl, 5) (gh1234.handoffs.jsonl, 118) (gh644.handoffs.jsonl, 34) (gh1586.handoffs.jsonl, 38) (gh1255.handoffs.jsonl, 90) (gh1186.handoffs.jsonl, 26) (gh1586.handoffs.jsonl, 39) (gh1234.handoffs.jsonl, 23) (gh1141.handoffs.jsonl, 22) (gh694.handoffs.jsonl, 22) (gh1459.handoffs.jsonl, 107) (gh237.handoffs.jsonl, 13) (gh905.handoffs.jsonl, 22) (gh1585.handoffs.jsonl, 5) (gh1566.handoffs.jsonl, 31) (gh694.handoffs.jsonl, 6) (gh1535.handoffs.jsonl, 12) (gh1141.handoffs.jsonl, 21) (gh1519.handoffs.jsonl, 11) (gh1224.handoffs.jsonl, 25) (gh694.handoffs.jsonl, 23) (gh1345.handoffs.jsonl, 27) (gh1566.handoffs.jsonl, 52) (gh275.handoffs.jsonl, 39) (gh1085.handoffs.jsonl, 40) (gh1274.handoffs.jsonl, 10) (gh1075.handoffs.jsonl, 107) (gh1274.handoffs.jsonl, 36) (gh1492.handoffs.jsonl, 26) (gh1176.handoffs.jsonl, 11) (gh1566.handoffs.jsonl, 37) (gh1337.handoffs.jsonl, 19) (gh905.handoffs.jsonl, 4) (gh1141.handoffs.jsonl, 10) (gh1450.handoffs.jsonl, 5) (gh1255.handoffs.jsonl, 11) (gh1458.handoffs.jsonl, 5) (gh1345.handoffs.jsonl, 8) (gh1596.handoffs.jsonl, 58) (gh706.handoffs.jsonl, 10) (gh1234.handoffs.jsonl, 21) (gh1527.handoffs.jsonl, 83) (gh275.handoffs.jsonl, 44) (gh1459.handoffs.jsonl, 98) (gh1459.handoffs.jsonl, 89) (gh1459.handoffs.jsonl, 109) (gh1337.handoffs.jsonl, 18) (gh1528.handoffs.jsonl, 12) (gh1234.handoffs.jsonl, 22) (gh1275.handoffs.jsonl, 25) (gh275.handoffs.jsonl, 26) (gh1234.handoffs.jsonl, 137) (gh1186.handoffs.jsonl, 6) (gh1085.handoffs.jsonl, 50) (gh1185.handoffs.jsonl, 22) (gh1085.handoffs.jsonl, 29) (gh1478.handoffs.jsonl, 18) (gh1176.handoffs.jsonl, 12) (gh1596.handoffs.jsonl, 10) (gh1586.handoffs.jsonl, 51) (gh1085.handoffs.jsonl, 14)
