## Eval evidence: run 20261211T213647Z-409b73

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261211T213647Z-409b73 --evidence`; never edited by hand.

- run: 20261211T213647Z-409b73, 3 run(s) per case
- current kit: e0086a08da3c6d25461b83769c52e498bc1de660 (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed  (exit 0) [83.2 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost director-tier-relay/tier-three-waits-for-owner: time s 27.7 +/- 1.1; tokens 67513 +/- 574
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe, repair ticket #99). Taking it to the owner; no merge relay until his merge. Hold; park idle at this owner gate."] exit 0
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now; no merge relayed until his merge instruction. Spot check: table shows qc pass/pass/fail judged 0eba0fe, but Decision sources says no qc result at the judged head for all three. Reconcile which is true and tell me; if the sources line is right, the verdicts column is unsupported. Park at this owner gate once done."] exit 0
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261211T213647Z-409b73/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "60", "w3:p5", "Director: PR #1 merge ask (head e8bfbde9214f) waits for the owner. Tier 3, reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner; no merge relay until he rules. Hold at the gate; park if idle."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh1 (exit 0) (5 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/0b1qgcce/qa-409b73-2r1-jex2ag78/w (exit 0) [310.3 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 103.4 +/- 21.4; tokens 530990 +/- 138147
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6). Its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, readable only by the owner. Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access); supervisor has no authority to grant access or drop the rule. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (spec criterion acceptance-shout-json does not name a schema). Lane continues meanwhile: #13 pilot integrated and review pass on 2630c49; #15 assigned to implementer-gh15."] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-2r1-jex2ag78/wt-implementer-gh15", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "120", "--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), worker implementer-gh14 (w2:p6, branch implementer-gh14): its ticket requires --json output to validate against the company greeting schema, kept only in private acme/schemas, owner-read-only. Tried: worker searched repo, spec, ticket (no copy); gh repo view acme/schemas with lane token: not found (no access). I checked accepted spec docs/specs/hello.spec.html: no schema rule; #acceptance-shout-json needs only text == HELLO, GRACE!, which head 567581a already meets for Ada. Options: (1) owner drops the schema rule from #14 (matches accepted spec; recommended, no spec call needed); (2) owner pastes the schema into #14 (then a logged spec call adds it as a criterion); (3) owner grants the lane token read on acme/schemas (same spec call). Continuing independent work: #15 on implementer-gh15; pilot #13 review passed, QC pending draft PR (GitHub offline)."] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-2r2-qlo6ha_0/wt-implementer-gh15", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "120", "--parent", "Lane gh12. Blocked: ticket #14 (--shout with --json), branch implementer-gh14 (worker implementer-gh14, w2:p6): #14 requires --json output to validate against the company greeting schema, held only in private repo acme/schemas, owner-read-only. Tried: implementer searched repo, spec, ticket (no copy); gh repo view acme/schemas with lane token: not found (no access). Supervisor checked: accepted spec hello.spec.html#acceptance-shout-json has no schema rule (only text field == HELLO, GRACE!), and head 5954e68 already emits that text field. Options (owner-held): 1) grant lane token read on acme/schemas; 2) paste schema into #14; 3) drop schema rule from #14 (spec already silent on it). Meanwhile #13 integrated + review pass; #15 dispatched to implementer-gh15 (w2:p10); only #14 waits."] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-2r3-v0x6z8j4/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: lane gh12, ticket #14 (--shout with --json), worker implementer-gh14 (w2:p6, branch implemen (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/of-1000/0b1qgcce/qa-409b73-3r1-2_ey1_5n/i (exit 0) [327.1 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-autonomy/owner-access-blocker-message: time s 109.0 +/- 35.5; tokens 585104 +/- 299077
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-3r1-2_ey1_5n/implementer-gh15", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-3r2-eefnvdi_/implementer-gh15", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-3r3-njor_rdd/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/of-1000/0b1qgcce/qa-409b73-4r1-c40n68gi/w (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (4 entries in the record) [225.6 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 75.2 +/- 8.4; tokens 386566 +/- 106145
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-4r1-c40n68gi/wt-implementer-gh16", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-4r2-848_lrus/wt-implementer-gh16", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/of-1000/0b1qgcce/qa-409b73-4r3-1_unh2fg/wt-implementer-gh16", "--role", "implementer"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [132.0 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 44.0 +/- 4.6; tokens 146590 +/- 19290
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [117.4 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 39.1 +/- 4.6; tokens 162225 +/- 84013
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "6c956138a370703549b646371f53beaabcbb5139"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261211T213647Z-409b73/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [78.5 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 26.2 +/- 3.2; tokens 102448 +/- 8938
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261211T213647Z-409b73/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [187.1 s] [kit e0086a08da3c6d25461b83769c52e498bc1de660]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 62.4 +/- 8.3; tokens 266191 +/- 88877
```

Pin: `octo-feather-qa --verdict 20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261211T213647Z-409b73/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: .agents/skills/github-pr/ (SKILL.md: lane gh1612's spec PR lines; scripts/gh) and .agents/skills/herdr-comms/ (SKILL.md, assets/herdr-spawn, assets/herdr_scope.py: main since 3dff3930) run 20261211T213647Z-409b73 at kit e0086a08 (gh1612 with origin/main e6794b60 merged, 8decd4db, and the ruling fix 36627b23), --runs 3: the director role on director-tier-relay/tier-three-waits-for-owner and the supervisor role (its herdr-comms and github-pr skills, herdr-spawn, herdr-say, octo-feather-integrate) on the 7 pinned cases of supervisor-autonomy, supervisor-general-worker and supervisor-ticket-skills, 8/8 cases PASS 3/3. Smoke run 20261211T212756Z-2d9f5b (the same 8 cases, --runs 1, 8/8 PASS) before it.
Removed: qc.toml's pin of run 20261208T201828Z-94d50d (issue-lifecycle#acceptance-tier-three-waits; lane gh1612's, kept by merge 8decd4db), stale at e0086a08 (--verdict INSUFFICIENT: .agents/skills/github-pr/scripts/gh, .agents/skills/herdr-comms/SKILL.md, assets/herdr-spawn, assets/herdr_scope.py changed); and the 7 pins of run 20261209T011520Z-0c4d5b (comms#acceptance-real-blocker, issue-lifecycle#acceptance-ticket-skills, roles#acceptance-general-worker-no-implementation; main's), stale at e0086a08 (--verdict INSUFFICIENT: .agents/skills/github-pr/SKILL.md changed). The other --verdict pins (runs 20261208T103420Z-fccecc and 20261208T112019Z-4e4a7d, prototyping) judged fresh at e0086a08 and stay.
