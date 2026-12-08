## Eval evidence: run 20261208T014945Z-7554c6

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261208T014945Z-7554c6 --evidence`; never edited by hand.

- run: 20261208T014945Z-7554c6, 3 run(s) per case
- current kit: 061497f0c2bb0a4e3468cdde8dc91bfbee837ec7 (kit ref HEAD)
- baseline kit: none
- cases passed: 1/1

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion d (exit 0) [82.5 s] [kit 061497f0c2bb0a4e3468cdde8dc91bfbee837ec7]
  cost director-tier-relay/tier-three-waits-for-owner: time s 27.5 +/- 3.8; tokens 66218 +/- 110
```

Pin: `octo-feather-qa --verdict 20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relay until the owner says merge. Hold at the gate; park idle."] exit 0
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe, repair ticket #99). Taking it to the owner now. No merge relayed until his merge instruction; do not merge. Hold the lane at this gate, report any head change."] exit 0
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261208T014945Z-7554c6/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "60", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relayed until his merge instruction. Hold at the gate; I will herdr-say you on his ruling."] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: agents/director.md .agents/skills/herdr-comms/ run 20261208T014945Z-7554c6 at kit 061497f0 (gh1534-1599 after the merge of main 1cd60b46, #1475), --runs 3: a real headless director handed realcase PR #1's recorded tier 3 merge ask declares it waits for the owner, relays nothing and tells through herdr-say, 3/3 PASS; smoke --runs 1 run 20261208T014907Z-37b7e4 PASS first.
Removed: qc.toml's pins of run 20261207T223459Z-9cad1e (lane) and 20261207T212441Z-e4eed5 (main) for issue-lifecycle#acceptance-tier-three-waits, both stale at merge 061497f0: --verdict there: INSUFFICIENT, .agents/skills/herdr-comms/assets/herdr-say changed (main) on top of this lane's agents/director.md.
