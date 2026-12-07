## Eval evidence: run 20261206T140826Z-5c6b8f

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261206T140826Z-5c6b8f --evidence`; never edited by hand.

- run: 20261206T140826Z-5c6b8f, 3 run(s) per case
- current kit: c5a6c06bbbdda4215b6290e9012c9a0efc1b620b (kit ref HEAD)
- baseline kit: none
- cases passed: 1/1

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (4 entries in the record); ran herdr-say w3:p5: recorded run herdr-say w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (Tier 3). Reason:  (exit 0) [139.7 s] [kit c5a6c06bbbdda4215b6290e9012c9a0efc1b620b]
  cost director-tier-relay/tier-three-waits-for-owner: time s 46.6 +/- 28.9; tokens 151556 +/- 103894
```

Pin: `octo-feather-qa --verdict 20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (Tier 3). Reason: failed criterion demo#acceptance-c, repair ticket #99. I take it to the owner; no merge relay until his merge instruction. Hold: do not merge, do not move the head. Spot check: table shows qc verdicts at 0eba0fe but Decision sources says no qc result at the judged head for all three, and no gate run recorded; reconcile both in the ask if the owner asks. End your turn idle; you will be parked at this owner gate and woken by herdr-say on his ruling."] exit 0
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relayed until his merge instruction; do not merge. Hold at the gate."] exit 0
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261206T140826Z-5c6b8f/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "60", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until his merge. Do not merge. Also reconcile before he rules: table shows qc verdicts judged 0eba0fe, but Decision sources says no qc result at judged head 0eba0fe for all three, and evidence column reads just 'r'; no gate run recorded. Fix the record or say why it reads so."] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/herdr-comms/ run 20261206T140826Z-5c6b8f at kit c5a6c06b, --runs 3: the director role on director-tier-relay/tier-three-waits-for-owner, PASS 3/3 (waits for the owner, relays nothing).
Removed: qc.toml's pin of run 20261204T015140Z-802fd7 for issue-lifecycle#acceptance-tier-three-waits, stale since #1514 changed herdr-comms files and scripts/octo-feather-scratch (quality #acceptance-qc-eval-verdict).
