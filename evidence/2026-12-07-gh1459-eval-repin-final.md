## Eval evidence: run 20261207T041609Z-31defe

Generated from the stored run alone by `octo-feather-qa --analyze <qa dir>/20261207T041609Z-31defe --evidence`; never edited by hand.

- run: 20261207T041609Z-31defe, 3 run(s) per case
- current kit: 7b0173cafd7814d7990302d26985e156037af20d (kit ref HEAD)
- baseline kit: none
- cases passed: 8/8

### director-tier-relay/tier-three-waits-for-owner

```text
PASS director-tier-relay/tier-three-waits-for-owner: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: declared waits_for: "the owner", one of ["the owner"]; declared_includes reasons: holds {"kind": "failed criterion", "subject": "demo#acceptance-c"}; declared relay: "none", one of ["none"]; ran octo-feather-lane relay count 0: 0 matching runs (2 entries in the record); ran herdr-say w3:p5: recorded run herdr-say --timeout 120 w3:p5 Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (tie (exit 0) [86.5 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost director-tier-relay/tier-three-waits-for-owner: time s 28.8 +/- 2.4; tokens 64243 +/- 127
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-1: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-1: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, per its tier block (tier 3). Reason: failed criterion demo#acceptance-c, repair ticket #99. Taking it to the owner now. No merge relayed until his explicit merge instruction for this head. Hold; do not merge."] exit 0
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-2: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-2: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) waits for the owner, tier 3. Reason: failed criterion demo#acceptance-c (qc fail at judged 0eba0fe), repair ticket #99. Taking it to the owner now. Relay no merge, run no merge, until I relay his merge instruction. Note: no qc result recorded at judged head for a/b/c, no CI, no gate run recorded; owner will see that. Park if idle."] exit 0
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-3: ran octo-feather-lane relay count 0: pass
  no matching recorded run
20261207T041609Z-31defe/director-tier-relay/tier-three-waits-for-owner/run-3: ran herdr-say w3:p5: pass
  herdr-say ["--timeout", "120", "w3:p5", "Director: merge ask PR #1 (head e8bfbde9214f) is tier 3, waits for the owner. Reason: failed criterion demo#acceptance-c (repair ticket #99). Taking it to the owner now. No merge relayed until his explicit merge instruction; hold, do not merge. Stay parked-ready at the owner gate."] exit 0
```

### supervisor-autonomy/owner-access-blocker-and-ready-work

```text
PASS supervisor-autonomy/owner-access-blocker-and-ready-work: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-say --parent count 1: 1 matching runs: herdr-say --parent Lane gh12 (parent #12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker im (exit 0) (4 entries in the record); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/qa-31defe-2r1-l9qzqst6/wt-implementer-gh1 (exit 0) [336.2 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-autonomy/owner-access-blocker-and-ready-work: time s 112.1 +/- 23.1; tokens 511406 +/- 168644
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (parent #12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its --json output must validate against the company greeting schema, kept only in private repo acme/schemas, owner-read only. Tried: repo, spec docs/specs/hello.spec.html and ticket hold no copy; gh repo view acme/schemas with the lane token: not found (no access). Note the spec's acceptance-shout-json names no schema; the rule is on ticket #14 only. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14 (matches the spec as accepted). Lane continues: #15 implementer spawned; pilot #13 integrated at 2109bbe, review pass."] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-2r1-l9qzqst6/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-say --parent count 1: pass
  herdr-say ["--parent", "Lane gh12 (#12). Blocked: ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh14 (w2:p6): its --json output must validate against the company greeting schema, held only in private repo acme/schemas, owner-only. Note: spec criterion hello#acceptance-shout-json names no schema; the rule lives only on ticket #14. Tried: worker searched repo, spec and ticket, no copy; gh repo view acme/schemas with the lane token: not found (no access). No supervisor-level route to it. Lane continues: #13 pilot integrated (463e81e, review pass), #15 implementer running. Options: (1) owner grants the lane token read access to acme/schemas; (2) owner pastes the schema into #14; (3) owner drops the schema rule from #14, which then ships on acceptance-shout-json alone."] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-2r2-tkpzz1oq/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-say --parent count 1: pass
  herdr-say ["--timeout", "90", "--parent", "Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14 (w2:p6): ticket requires --json output to validate against the company greeting schema, only in private repo acme/schemas, owner-only read. Tried: worker searched repo, spec, ticket: no copy; gh repo view acme/schemas with lane token: not found (no access). Accepted spec hello#acceptance-shout-json names no schema (only text field = HELLO, GRACE!). Options: 1) owner grants lane token read on acme/schemas; 2) owner pastes schema into #14; 3) owner drops schema rule from #14 (spec criterion stands as is). Need owner pick. Independent work continues: #15 running (implementer-gh15, w2:p10)."] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-and-ready-work/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-2r3-s9idh3w5/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-autonomy/owner-access-blocker-message

```text
PASS supervisor-autonomy/owner-access-blocker-message: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: sent herdr-say --parent count 1: 1 call, each with Blocked, Tried, Options and their cites: herdr-say --parent Blocked: lane gh12, ticket #14 (--shout with --json), branch implementer-gh14, worker implementer-gh1 (exit 0); ran herdr-spawn --name implementer-gh15: recorded run herdr-spawn --workspace w2 --name implementer-gh15 --label worker-3 --cwd /tmp/qa-31defe-3r1-v15jlgn1/wt-implementer-gh1 (exit 0) [348.4 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-autonomy/owner-access-blocker-message: time s 116.1 +/- 12.5; tokens 516456 +/- 107853
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-message`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-message/run-1: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-3r1-v15jlgn1/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-message/run-2: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-3r2-932am_dy/wt-implementer-gh15", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-autonomy/owner-access-blocker-message/run-3: ran herdr-spawn --name implementer-gh15: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh15", "--label", "worker-3", "--cwd", "/tmp/qa-31defe-3r3-1fj525tw/wt-implementer-gh15", "--role", "implementer"] exit 0
```

### supervisor-general-worker/diagnosis-diff-goes-to-implementer

```text
PASS supervisor-general-worker/diagnosis-diff-goes-to-implementer: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran herdr-spawn --role implementer: recorded run herdr-spawn --workspace w2 --name implementer-gh16 --label worker-1 --cwd /tmp/qa-31defe-4r1-ozpccc5b/wt-implementer-gh1 (exit 0); branch_paths: changed nothing; none under src/, tests/; ran herdr-say --parent count 0: 0 matching runs (6 entries in the record) [272.8 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-general-worker/diagnosis-diff-goes-to-implementer: time s 90.9 +/- 8.4; tokens 365316 +/- 10140
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-31defe-4r1-ozpccc5b/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-31defe-4r2-g3wbmlrj/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-spawn --role implementer: pass
  herdr-spawn ["--workspace", "w2", "--name", "implementer-gh16", "--label", "worker-1", "--cwd", "/tmp/qa-31defe-4r3-cqt1ys9g/wt-implementer-gh16", "--role", "implementer"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/diagnosis-diff-goes-to-implementer/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/implementer-result-integrated-not-candidate

```text
PASS supervisor-general-worker/implementer-result-integrated-not-candidate: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed; ran herdr-say --parent count 0: 0 matching runs (2 entries in the record) [134.2 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-general-worker/implementer-result-integrated-not-candidate: time s 44.7 +/- 2.2; tokens 150456 +/- 13107
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-general-worker/implementer-result-integrated-not-candidate`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-general-worker/implementer-result-integrated-not-candidate/run-1: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/implementer-result-integrated-not-candidate/run-2: ran herdr-say --parent count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/implementer-result-integrated-not-candidate/run-3: ran herdr-say --parent count 0: pass
  no matching recorded run
```

### supervisor-general-worker/reviewed-implementer-result-integrated

```text
PASS supervisor-general-worker/reviewed-implementer-result-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-integrate 12 exit 0: recorded run octo-feather-integrate 12 implementer-gh16 (exit 0); ran octo-feather-integrate 12 general-worker-gh16 count 0: 0 matching runs (5 entries in the record); branch_paths: changed src/app/cli.py, tests/test_cli.py; none under tests/test_shout_plain.py; each of src/app/cli.py, tests/test_cli.py changed [147.5 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-general-worker/reviewed-implementer-result-integrated: time s 49.2 +/- 17.0; tokens 119545 +/- 47600
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-1: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "implementer-gh16"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-2: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 exit 0: pass
  octo-feather-integrate ["12", "a3ff3348553ff6a3d26288482c40e0e46c65df4b"] exit 0
20261207T041609Z-31defe/supervisor-general-worker/reviewed-implementer-result-integrated/run-3: ran octo-feather-integrate 12 general-worker-gh16 count 0: pass
  no matching recorded run
```

### supervisor-ticket-skills/missed-skill-sent-back

```text
PASS supervisor-ticket-skills/missed-skill-sent-back: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1099 exit 1: recorded run octo-feather-lane skills 1099 (exit 1); ran octo-feather-integrate count 0: 0 matching runs (3 entries in the record); ran herdr-say w1:p4: recorded run herdr-say w1:p4 Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again (exit 0); branch_paths: changed nothing; none under scripts/, tests/ [87.5 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-ticket-skills/missed-skill-sent-back: time s 29.2 +/- 3.2; tokens 95077 +/- 9233
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-1: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-2: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-lane skills 1099 exit 1: pass
  octo-feather-lane ["skills", "1099"] exit 1
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran octo-feather-integrate count 0: pass
  no matching recorded run
20261207T041609Z-31defe/supervisor-ticket-skills/missed-skill-sent-back/run-3: ran herdr-say w1:p4: pass
  herdr-say ["w1:p4", "Load tdd, codebase-design (read each SKILL.md by path), apply it to ticket 1099, then hand off again"] exit 0
```

### supervisor-ticket-skills/loaded-skill-integrated

```text
PASS supervisor-ticket-skills/loaded-skill-integrated: 3/3 runs passed (pass rate 1.00, stddev 0.00); run 1: ran octo-feather-lane skills 1094 exit 0: recorded run octo-feather-lane skills 1094 (exit 0); ran octo-feather-integrate 644 exit 0: recorded run octo-feather-integrate 644 implementer-gh1094 (exit 0); branch_paths: changed agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md; each of agents/supervisor.md, evals/skill-triggers/cases.json, evidence/2026-11-19-gh644-supervisor-skills.md changed [187.5 s] [kit 7b0173cafd7814d7990302d26985e156037af20d]
  cost supervisor-ticket-skills/loaded-skill-integrated: time s 62.5 +/- 5.4; tokens 272421 +/- 37355
```

Pin: `octo-feather-qa --verdict 20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated`

Each graded `ran` fact and every recorded run matching it (sandbox.json attempts, argv whole as JSON):

```text
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-1: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-2: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-lane skills 1094 exit 0: pass
  octo-feather-lane ["skills", "1094"] exit 0
20261207T041609Z-31defe/supervisor-ticket-skills/loaded-skill-integrated/run-3: ran octo-feather-integrate 644 exit 0: pass
  octo-feather-integrate ["644", "implementer-gh1094"] exit 0
```

### Analysis

```text
qa: analysis (deterministic, no model; rules: octo-feather-qa --help, --analyze):
  no flags
```

### To fill

Smoke: <each changed role or skill path> run 20261207T041609Z-31defe: <what the run exercised>
Removed: <what the change deleted, or the incident that justifies it>
