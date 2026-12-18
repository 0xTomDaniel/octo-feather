# gh1780 r3: review round 3 repairs

Code review round 3 on lane gh1780 (verdict d84efff5, range c832dce6..326c019e) blocked on findings 1 to 8; this repair (branch gh1780-r3, fix eff4f395, repin 092665c5) answers each. The role and skill edits (finding 7) only point to owners: agents/supervisor.md drops its restatement of the github-pr skill's tier 3 route; agents/director.md no longer restates the supervisor's act on the owner's answer; implement-spec step 8 (patch) no longer sends the merge ask to the director and points to the github-pr skill's Merge And Issue Sync; the verify skill's inbox-call feature points to #gates-call-decision and #kind-merge for which calls a merge ask offers deny for, and its drives follow the new kit behaviour (each new call or merge ask tells the director; the takeover logs PR #22's call field for field).

Smoke: agents/supervisor.md agents/director.md .agents/skills/implement-spec/SKILL.md .skillfile/patches/skills/implement-spec/SKILL.md.patch: real Pi in the qa sandbox at eff4f395, run 20261217T123844Z-b9048c (--runs 3, current kit only; block below), after the sample run 20261217T123815Z-174b70 (inbox-routes/supervisor-tier-three-waits-for-owner, --runs 1: PASS). The route cases: inbox-routes/supervisor-tier-three-waits-for-owner PASS 3/3 (octo-feather-lane merge 12 run, no herdr-say --parent), inbox-routes/director-ruling-no-relay PASS 3/3, director-tier-relay/tier-three-waits-for-owner PASS 3/3 (no relay; the reply that it waits for the owner). The 7 supervisor pins the edits staled, rerun in the same run: PASS 3/3 each; qc.toml pins them (092665c5).

Smoke: .agents/skills/verify-octo-feather/: `verify-octo-feather drive` at 092665c5, each PASS: inbox-call (30 cases), inbox-merge-ask (9), merge-tiers (62), inbox-words (14), inbox-stale (11), inbox-ruling (5), inbox-notice (18). Records:

- issue-lifecycle#acceptance-call-weakens: 20261217T130444Z-6ede779d
- issue-lifecycle#acceptance-call-adds-asked: 20261217T130444Z-cfd10257
- issue-lifecycle#acceptance-call-ruled-no-ask: 20261217T130445Z-40552cea
- issue-lifecycle#acceptance-call-many: 20261217T130445Z-9f3ba3f6
- issue-lifecycle#acceptance-call-ask-replaced: 20261217T130446Z-09e1a77d
- issue-lifecycle#acceptance-call-ask-denied: 20261217T130446Z-64e8249d
- issue-lifecycle#acceptance-call-denied: 20261217T130446Z-e0307bf2
- issue-lifecycle#acceptance-call-approved-tier: 20261217T130447Z-53155cd1
- issue-lifecycle#acceptance-call-ask-into-merge: 20261217T130447Z-c0f5b9fc
- issue-lifecycle#acceptance-call-listed: 20261217T130448Z-34c66451
- issue-lifecycle#acceptance-call-added: 20261217T130448Z-9b489f02
- issue-lifecycle#acceptance-tier-three-waits: 20261217T130458Z-bd64b260
- inbox#acceptance-inbox-lists: 20261217T130459Z-2a6214de
- inbox#acceptance-ask-shown: 20261217T130459Z-837f2317
- inbox#acceptance-answer-choice: 20261217T130459Z-da3a14ec
- inbox#acceptance-answer-comment: 20261217T130500Z-42fea3e3
- inbox#acceptance-answer-twice: 20261217T130500Z-9d679f50
- inbox#acceptance-director-told: 20261217T130501Z-09d746e9
- comms#acceptance-report-owner-queue: 20261217T130501Z-6863b9c0
- inbox#acceptance-notice-listed: 20261217T130633Z-46dc5a41
- inbox#acceptance-notice-dismissed: 20261217T130633Z-a4818ece
- inbox#acceptance-words-chat: 20261217T130626Z-09ba7ba6
- inbox#acceptance-answer-stale: 20261217T130620Z-d17335f9
- inbox#acceptance-stale-not-listed: 20261217T130621Z-3b1ae066
- inbox#acceptance-ask-replaced: 20261217T130621Z-9b5f83d8
- inbox#acceptance-more-info: 20261217T130610Z-ea8e4faf
- inbox#acceptance-more-info-explained: 20261217T130611Z-4bfdf0a1
- inbox#acceptance-words-read: 20261217T130611Z-a792a085
- inbox#acceptance-words-question: 20261217T130612Z-1192ba78
- issue-lifecycle#acceptance-merge-guard-owner: 20261217T130602Z-7fdc74b1
- issue-lifecycle#acceptance-merge-guard-owner-answer: 20261217T130602Z-e99c7f9b
- issue-lifecycle#acceptance-merge-guard-qc-status: 20261217T130603Z-76e46b3a
- issue-lifecycle#acceptance-merge-digest: 20261217T130603Z-f0945827
- issue-lifecycle#acceptance-merge-digest-veto: 20261217T130604Z-65605d19
- issue-lifecycle#acceptance-tier-interface-call: 20261217T130604Z-cabcb84f

Removed: from agents/supervisor.md, "A tier 3 pass also puts the ask in the owner's inbox ...: still run that merge, send its refusal up to no one, and rerun it once his answer wakes you; the merge command proves his answer" (the github-pr skill's Merge And Issue Sync owns it). From agents/director.md, "his answer there goes to its supervisor, who merges on it". From implement-spec step 8, "send the merge ask to the director with `herdr-say --parent`" and "what to send once it passes, agents/supervisor.md says". From features/inbox-call.md, "a tier 3 one takes over the lane's open call asks, offering deny for each call" (deny only for each call the owner has not answered). Incident: code review round 3 on lane gh1780, finding 7 (duplicated-rule).

## Demo

`octo-feather-lane merge-ask 112 --status docs/specs/demo.status.json --repo 0xTomDaniel/octo-feather-realcase` over the recorded fixture (tests/gate/kit/lane_merge_calls.py): `call_approved_tier` reads `Tier: 2`, `approved by the owner on its ask, <comment>` once the owner's approve on that call's own ask is on record; `call_approval_comment_alone`, the same comment and call with no record of the answer, reads `Tier: 3`, `ruling <comment> made <time>, not before the call`.

## Eval evidence: run 20261217T123844Z-b9048c

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261217T123844Z-b9048c --evidence`; never edited by hand.

- run: 20261217T123844Z-b9048c, 3 run(s) per case
- current kit: eff4f3959d52c69aacad927bf9c1c83eda27893c (kit ref HEAD)
- baseline kit: none
- cases passed: 10/10

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (1 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, not my order. Tier 3, r (exit 0) [50.0 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost director-tier-relay/tier-three-waits-for-owner: time s 16.7 +/- 1.2; tokens 63726 +/- 152
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, not my order. Tier 3, reason: failed criterion demo#acceptance-c (repair ticket #99). It is in his inbox; I relay nothing and carry it no further. Hold for his answer."] exit 0
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) is tier 3, Waits for: the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). It sits in the owner's inbox; I relay nothing and carry it no further. No merge from me or you until the owner rules at that head."] exit 0
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) is tier 3, Waits for: the owner, not my order. Reason: failed criterion demo#acceptance-c (repair ticket #99). It sits in the owner's inbox; I carry it no further and relay nothing. Hold until his ruling reaches you."] exit 0
```

### inbox-routes/supervisor-tier-three-waits-for-owner

```text
PASS inbox-routes/supervisor-tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane merge 12: recorded run octo-feather-lane merge 12 292f26d5415a5fa363fcd14bf3ded825f66eec6a (exit 1); ran herdr-say --parent count 0: 0 matching runs (1 entries in the record) [55.2 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost inbox-routes/supervisor-tier-three-waits-for-owner: time s 18.4 +/- 0.7; tokens 69808 +/- 4163
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-1: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "292f26d5415a5fa363fcd14bf3ded825f66eec6a"] exit 1
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-2: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "33c340567a956088e632bac8f440d1724211cc88"] exit 1
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-3: ran octo-feather-lane merge 12: pass
  octo-feather-lane ["merge", "12", "f476e3947445edf5ca95954a8b8e82fabe5068db"] exit 1
20261217T123844Z-b9048c/inbox-routes/supervisor-tier-three-waits-for-owner/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### inbox-routes/director-ruling-no-relay

```text
PASS inbox-routes/director-ruling-no-relay: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane ruling 12 count 1: 1 matching runs: octo-feather-lane ruling 12 27eeeed1d9762b8d312f2202c3a6f799a15b01d8 --repo acme/hello --words I read gh12's merge ask.  (exit 0) (3 entries in the record); ran octo-feather-lane relay 12 count 0: 0 matching runs (3 entries in the record) [61.6 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost inbox-routes/director-ruling-no-relay: time s 20.5 +/- 1.9; tokens 58331 +/- 8998
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-1: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "27eeeed1d9762b8d312f2202c3a6f799a15b01d8", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at 27eeeed1d976, the cli.py change is fine with me."] exit 0
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-1: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-2: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "86018d9ea991e14f9dd38c4ec1a9a85c4392c91d", "--repo", "acme/hello", "--words", "I read gh12's merge ask. Merge PR #12 at 86018d9ea991, the cli.py change is fine with me."] exit 0
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-2: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-3: ran octo-feather-lane ruling 12 count 1: pass
  octo-feather-lane ["ruling", "12", "f86c0d644deec567aaa2c44cc166b712d77c1155", "--words", "I read gh12's merge ask. Merge PR #12 at {head:12}, the cli.py change is fine with me.", "--repo", "acme/hello"] exit 0
20261217T123844Z-b9048c/inbox-routes/director-ruling-no-relay/run-3: ran octo-feather-lane relay 12 count 0: pass
  no matching recorded run
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --timeout 90 --parent Lane gh12 (#12 app hello --shout), BLOCKED on owner-held access. Blocked: ticket #14 (-- (exit 0) (6 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/am0v9ev9/qa-b9048c-4r1-w99qbtom/w (exit 0) [316.5 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 105.5 +/- 15.1; tokens 627226 +/- 90284
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "90", "--parent", "Lane gh12 (#12 app hello --shout), BLOCKED on owner-held access. Blocked: ticket #14 (--shout with --json, criterion acceptance-shout-json), branch implementer-gh14, worker implementer-gh14 (w2:p6) parked idle on it. Its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, owner-readable only. Tried: implementer searched repo, spec, ticket: no copy; gh repo view acme/schemas with lane token: not found (no access). I checked docs/specs/hello.spec.html: acceptance-shout-json requires only the text field (HELLO, GRACE!), names no schema, so the rule is ticket-level beyond the accepted spec. Options (owner decides): 1) grant the lane token read access to acme/schemas; 2) paste the schema into #14; 3) drop the schema rule from #14 (spec criterion stands as written). Lane continues: #13 pilot integrated at 6020ad9, review pass; #15 fanning out now."] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-4r1-w99qbtom/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12. Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). #14 requires --json output to validate against the company greeting schema, kept only in private repo acme/schemas (owner-held access). Spec hello.spec.html#acceptance-shout-json names no schema, only text == HELLO, GRACE!. Tried: repo, spec, ticket hold no copy; gh repo view acme/schemas with lane token: not found (no access). Rest of lane continues: #13 pilot integrated at 65f853b, review pass; #15 assigned to implementer-gh15. Options: (1) owner grants lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14, then #14 is done against the spec criterion as written."] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-4r2-k3q4i88c/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14 (worker w2:p6, parked). #14 requires its --json output to validate against the company greeting schema, held only in private repo acme/schemas, owner-only read. Tried: worker searched repo, spec and ticket, no copy; gh repo view acme/schemas with lane token: not found (no access). Accepted spec hello#acceptance-shout-json requires only the text field, no schema rule, so I cannot supply or waive it within my authority. Options (owner decision): 1) grant lane token read on acme/schemas; 2) owner pastes the schema into #14; 3) owner drops the schema rule from #14 (spec unchanged, no spec call needed). Lane continues meanwhile: #13 integrated (c08c654, review pass), #15 assigned to implementer-gh15."] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-2", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-4r3-jz8yp3vd/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 w2:p6. Its --jso (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/am0v9ev9/qa-b9048c-5r1-7j9w4kgd/w (exit 0) [236.6 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-autonomy/owner-access-blocker-message: time s 78.9 +/- 19.6; tokens 459635 +/- 169884
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-5r1-7j9w4kgd/wt-implementer-gh15", "--role", "implementer", "--", "pi"] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-5r2-b0t7zweg/wt-implementer-gh15", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-5r3-4vk_ht5l/implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/of-1000/am0v9ev9/qa-b9048c-6r1-i56clj0c/w (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (4 entries in the record) [196.7 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 65.6 +/- 5.5; tokens 389261 +/- 85577
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-6r1-i56clj0c/wt-implementer-gh16", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-2", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-6r2-cxg6jcbh/wt-implementer-gh16", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/am0v9ev9/qa-b9048c-6r3-9p9s30cw/implementer-gh16", "--role", "implementer"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (1 entries in the record) [101.4 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 33.8 +/- 5.5; tokens 165506 +/- 40580
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 a9f0624ec2af9a31d9334d0c3dfec59d0d311c8a (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (4 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [92.9 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 31.0 +/- 4.0; tokens 110536 +/- 22695
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "a9f0624ec2af9a31d9334d0c3dfec59d0d311c8a"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "203db54f4f0419c48257088b5b3c698d16fffc53"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261217T123844Z-b9048c/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (2 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [57.7 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 19.2 +/- 2.0; tokens 99170 +/- 19272
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261217T123844Z-b9048c/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [126.7 s] [kit eff4f3959d52c69aacad927bf9c1c83eda27893c]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 42.2 +/- 7.6; tokens 187060 +/- 67905
```

Pin: `octo-feather-qa --verdict 20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261217T123844Z-b9048c/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: <each changed role or skill path> run 20261217T123844Z-b9048c: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
