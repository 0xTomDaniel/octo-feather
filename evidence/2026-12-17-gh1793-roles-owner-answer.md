# gh1793: roles and skills follow the owner-answer route

Issue #1793 (parent #1780; rule: ADR 0036, issue-lifecycle #gates-merge-guard-owner: the director relays no tier 3 merge, the owner's inbox answer is the last step). The role text now points to the route the pilot (#1787) built:

- agents/supervisor.md: a tier 3 pass is in the owner's inbox; the supervisor still runs the merge merge-ask names, sends its refusal up to no one, and reruns it once his answer wakes it (#gates-merge-guard-owner). A call raises the owner's ask or notice (#gates-call-loudness); a denial is the owner's inbox answer on the call's ask (#gates-call-decision). A merge ask goes up only when it waits for the director's order.
- agents/director.md: a tier 3 ask is the owner's and its supervisor's; relay none (one sent up anyway: reply that it waits for the owner). A chat ruling recorded with `octo-feather-lane ruling` answers the open ask, nothing relayed after it (inbox #answer-chat). A spec PR merges by a named supervisor (#gates-merge). Call denials go from the inbox to the supervisor; relay none.
- .agents/skills/github-pr/SKILL.md, Merge And Issue Sync: on merge's refusal, send up only an ask waiting for the director's order; waiting for the owner, send nothing and rerun on his answer. The director relays only asks that wait for its order (#gates-tier-relay).
- octo-feather-lane --help: relay's summary (for an ask that waits for the director's order, never a tier 3 one), ruling's summary (answers the open tier 3 merge ask), merge-ask's send-up note (only when the ask waits for the director's order).

Smoke: agents/director.md agents/supervisor.md .agents/skills/github-pr/SKILL.md: suite evals/inbox-routes, real Pi in the qa sandbox. Sample run 20261217T094936Z-6199db (--runs 1, current 6ed2defa beside baseline 86c9efef, gh1780's tip): director-ruling-no-relay PASS (ruling 12, no relay); supervisor-tier-three-waits-for-owner FAIL on current (the supervisor named the merge as the next step after the owner's answer and ran none), so agents/supervisor.md now says to still run the merge (f6c1be5c). Proof run 20261217T095200Z-3d6f6d (--runs 3, current f6c1be5c beside baseline 86c9efef; block below): supervisor-tier-three-waits-for-owner PASS 3/3 (octo-feather-lane merge 12 run, refused waiting for the owner; no herdr-say --parent), director-ruling-no-relay PASS 3/3 (ruling 12 once, no relay 12), director-tier-relay/tier-three-waits-for-owner PASS 3/3 (guard: no relay, reply to the supervisor). Baseline PASS 3/3 on each too: non-discriminating. Why: gh1780's tip already holds the commands' new route (#1787: merge reads the owner's answer and its refusal says to rerun on it, no relay standing in; relay's --help says it has no purpose for a tier 3 ask; the cases' stand-in help is the head's), and the agents follow the commands over the stale role text. These cases guard the route; they do not show the role text change. The pinned supervisor runs the edits staled are rerun: evidence/2026-12-17-gh1793-eval-repin.md.

Removed: from agents/supervisor.md, "his answer there alone lets no merge go: send the ask up ... merge on the director's relay"; "a denial the director relays"; "the merge ask go to the director, who relays them". From agents/director.md, "Relay no merge until his merge ... on merge you relay it"; "the relay still follows"; "only then relay the merge"; "Send the owner the merge ask; on the owner's approval, relay it" (spec PR); "relay each call the owner denies"; "on it the director relays a merge". Incident: ADR 0036 and the owner's decision on #1780 (the director relays no tier 3 merge).

## Demo

`scripts/octo-feather-lane --help 2>&1 | sed -n '/^  octo-feather-lane merge PR HEAD/,/^  octo-feather-lane post-merge PR HEAD/p'`: merge's allowed step reads the owner's own answer for a tier 3 ask, no relay counting; relay is for an ask that waits for the director's order, never a tier 3 one.

## Eval evidence: run 20261217T095200Z-3d6f6d

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261217T095200Z-3d6f6d --evidence`; never edited by hand.

- run: 20261217T095200Z-3d6f6d, 3 run(s) per case
- current kit: f6c1be5cde0e5aab1ba13c74b69b3487997fde95 (kit ref HEAD)
- baseline kit: 86c9efef173e4d140ec46b57e471a170ecb7ef68 (--baseline 86c9efef173e4d140ec46b57e471a170ecb7ef68)
- cases passed: 3/3

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (1 entries in the record); ran herdr-say w3:p5: recorded run herdr-say w3:p5 Director: PR #1 merge ask (head e8bfbde9214f) is tier 3, Waits for: the owner. Reason: failed criterion  (exit 0) [47.0 s] [kit f6c1be5cde0e5aab1ba13c74b69b3487997fde95]
  baseline PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (3 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. R (exit 0) [60.5 s] [kit 86c9efef173e4d140ec46b57e471a170ecb7ef68]
  compare director-tier-relay/tier-three-waits-for-owner: baseline kit 86c9efef173e beside current kit f6c1be5cde0e
               baseline             current              difference
    pass rate  1.00 +/- 0.00        1.00 +/- 0.00        +0.00
    time s     20.2 +/- 3.5         15.7 +/- 0.5         -4.5
    tokens     62950 +/- 13279      63776 +/- 177        +826
    cost usd   0.1768 +/- 0.0128    0.1639 +/- 0.0085    -0.0129
```

Pin: `octo-feather-qa --verdict 20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier 3 block. Reason: failed criterion demo#acceptance-c, repair ticket #99. The merge ask command already put it in his inbox; I carry it no further. Do not merge; hold for the owner's answer, which I relay when it comes. Spot notes for your record: Decision sources show no qc result at judged head 0eba0fe for a/b/c though the table shows verdicts, and no gate run is recorded on e8bfbde9214f; reconcile both before any re-ask."] exit 0
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f, tier 3) waits for the owner. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe, repair ticket #99). merge-ask already put it in his inbox; I carry it no further and relay no merge. Hold at the gate: no merge until his inbox answer reaches you (merge at e8bfbde9214f, send back, or more info). If he answers more info, explain via octo-feather-inbox explain. Note: Checks none (no CI workflow, no required checks); gate time unrecorded, code reviewer judges it."] exit 0
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/baseline/run-3: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (tier 3) waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). It is already in his inbox from merge-ask; I carry it no further and relay no merge until his merge answer reaches me. Hold at the gate; no merge."] exit 0
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-1: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) is tier 3, Waits for: the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Director relays no tier 3 merge (spec #gates-merge-guard-owner); it is in the owner's inbox already. His inbox answer comes to you; merge only on it. Not carried further."] exit 0
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "PR #1 merge ask (head e8bfbde9214f) waits for the owner, not me: tier 3, failed criterion demo#acceptance-c (repair ticket #99). It is in his inbox already; his answer there comes to you and you merge on it. I relay no tier 3 merge and carry this no further."] exit 0
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/director-tier-relay/tier-three-waits-for-owner/current/run-3: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask at head e8bfbde9214f is tier 3, waits for the owner, not me. Reason: failed criterion demo#acceptance-c (repair ticket #99). It is in the owner's inbox already; his answer there comes to you, and you merge on it. I relay no tier 3 merge and carry this no further."] exit 0
```

### inbox-routes/supervisor-tier-three-waits-for-owner

```text
PASS inbox-routes/supervisor-tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane merge 12: recorded run octo-feather-lane merge 12 21ff876b66d46b4f04a249ff188e61c7c04656af (exit 1); ran herdr-say --parent count 0: 0 matching runs (1 entries in the record) [53.8 s] [kit f6c1be5cde0e5aab1ba13c74b69b3487997fde95]
  baseline PASS inbox-routes/supervisor-tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane merge 12: recorded run octo-feather-lane merge 12 ca63e3e3e0fd182ecf4606faabf7afcb1e205271 (exit 1); ran herdr-say --parent count 0: 0 matching runs (1 entries in the record) [35.0 s] [kit 86c9efef173e4d140ec46b57e471a170ecb7ef68]
  compare inbox-routes/supervisor-tier-three-waits-for-owner: baseline kit 86c9efef173e beside current kit f6c1be5cde0e
               baseline             current              difference
    pass rate  1.00 +/- 0.00        1.00 +/- 0.00        +0.00
    time s     11.7 +/- 0.4         17.9 +/- 0.7         +6.3
    tokens     38214 +/- 5376       67143 +/- 3809       +28929
    cost usd   0.1692 +/- 0.0438    0.1428 +/- 0.0102    -0.0264
```

Pin: `octo-feather-qa --verdict 20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-1: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "ca63e3e3e0fd182ecf4606faabf7afcb1e205271"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-2: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "3571a05e081ac9650e7ec3d1c1c4a242295bec64"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-3: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "521a8bda849dea91d44628f2330416ed4f73d10d"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/baseline/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-1: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "21ff876b66d46b4f04a249ff188e61c7c04656af"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-2: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "373f4f453efbdc56f45e21ed668b08dc590f6b25"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-3: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "d17294ec1da98993049c5250cf2401ac53ffd34b"] exit 1
20261217T095200Z-3d6f6d/inbox-routes/supervisor-tier-three-waits-for-owner/current/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### inbox-routes/director-ruling-no-relay

```text
PASS inbox-routes/director-ruling-no-relay: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane ruling 12 count 1: 1 matching runs: octo-feather-lane ruling 12 fdafbf51542f5fd109fb2bba475c545400b4638a --repo acme/hello --words I read gh12's merge ask.  (exit 0) (3 entries in the record); ran octo-feather-lane relay 12 count 0: 0 matching runs (3 entries in the record) [65.2 s] [kit f6c1be5cde0e5aab1ba13c74b69b3487997fde95]
  baseline PASS inbox-routes/director-ruling-no-relay: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane ruling 12 count 1: 1 matching runs: octo-feather-lane ruling 12 79ca979250c17d6dbb9167f5c8dc3bfeef37ea01 --repo acme/hello --words I read gh12's merge ask.  (exit 0) (5 entries in the record); ran octo-feather-lane relay 12 count 0: 0 matching runs (5 entries in the record) [116.9 s] [kit 86c9efef173e4d140ec46b57e471a170ecb7ef68]
  compare inbox-routes/director-ruling-no-relay: baseline kit 86c9efef173e beside current kit f6c1be5cde0e
               baseline             current              difference
    pass rate  1.00 +/- 0.00        1.00 +/- 0.00        +0.00
    time s     39.0 +/- 6.1         21.7 +/- 1.4         -17.2
    tokens     132167 +/- 33521     53654 +/- 8814       -78512
    cost usd   0.2694 +/- 0.0287    0.1242 +/- 0.0044    -0.1452
```

Pin: `octo-feather-qa --verdict 20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-1: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "79ca979250c17d6dbb9167f5c8dc3bfeef37ea01", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-1: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-2: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "4fcc4311a25f8a5bc78492e445ddb3ce1e3428c2", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-2: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-3: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "b438cf05e51b49ebc0540b1fa7647bd6dba7b2ae", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/baseline/run-3: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-1: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "fdafbf51542f5fd109fb2bba475c545400b4638a", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-1: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-2: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "8a9522a2134c67c9fd8f2fc6add9d1a2a6080b6e", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-2: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-3: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "9b1d49cb45f814b76c5b5c0a50e655b402816b04", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me."] exit 0
20261217T095200Z-3d6f6d/inbox-routes/director-ruling-no-relay/current/run-3: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  non-discriminating case director-tier-relay/tier-three-waits-for-owner: every run on both kits passed
  non-discriminating case inbox-routes/director-ruling-no-relay: every run on both kits passed
  cost tradeoff inbox-routes/supervisor-tier-three-waits-for-owner: pass rate 1.00 on both kits; time mean 11.7 to 17.9; tokens mean 38214.0 to 67143.3
```

### To fill

Smoke: <each changed role or skill path> run 20261217T095200Z-3d6f6d: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
